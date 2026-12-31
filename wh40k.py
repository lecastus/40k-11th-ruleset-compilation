"""Acervo pessoal de Warhammer 40,000 11e. Python 3.10+, sem pip."""
import argparse
import csv
import datetime as dt
import hashlib
import html
import io
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import time
import unicodedata
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
from urllib.request import Request, build_opener, HTTPRedirectHandler
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
STORE = ROOT / 'acervo-11'
CONF = json.loads((ROOT / 'fontes.json').read_text('utf8'))
WA = 'https://wahapedia.ru/wh40k11ed/'
GW = 'https://assets.warhammer-community.com/'
MINIMUM = set("""Factions Source Datasheets Datasheets_abilities Datasheets_keywords
Datasheets_models Datasheets_options Datasheets_wargear Datasheets_unit_composition
Datasheets_models_cost Datasheets_stratagems Datasheets_enhancements
Datasheets_detachment_abilities Datasheets_leader Stratagems Abilities
Enhancements Detachment_abilities Detachments Detachments_chapter_dp
Last_update Enhancements_wargear""".split())
csv.field_size_limit(16_000_000)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf8', newline='\n')


def dump(path, obj):
    write(path, json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def allowed(url):
    p = urlsplit(url)
    hosts = {'www.warhammer-community.com', '40k-rules.warhammer-community.com',
             'assets.warhammer-community.com'}
    if p.scheme == 'https' and (p.netloc in hosts or (
            p.netloc in {'wahapedia.ru', 'www.wahapedia.ru'}
            and p.path.startswith('/wh40k11ed/') and '..' not in unquote(p.path))):
        return url
    raise ValueError('Fora das origens ou da edição permitidas: ' + url)


class Redirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req, fp, code, msg, headers, allowed(newurl))


def get(url):
    req = Request(allowed(url), headers={'User-Agent': '40k11-Rules-Reference/1.0 (personal research)'})
    for attempt in range(3):
        try:
            time.sleep(0.45 + (2 ** attempt if attempt else 0))
            with build_opener(Redirects).open(req, timeout=50) as res:
                allowed(res.geturl())
                data = res.read(120_000_001)
                if not 0 < len(data) <= 120_000_000:
                    raise ValueError('Tamanho inesperado')
                return data
        except OSError as e:
            if attempt == 2 or getattr(e, 'code', None) in (403, 404):
                raise


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links, self.words, self.skip = [], [], 0
        self.feed(text)
        self.close()
        self.text = '\n'.join(' '.join(s.split()) for s in ''.join(self.words).splitlines() if s.strip())

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.links.append(dict(attrs).get('href') or '')
        if tag in ('script', 'style', 'noscript', 'svg'):
            self.skip += 1
        if tag in ('br', 'li', 'tr', 'p', 'div', 'hr', 'h1', 'h2', 'h3', 'h4'):
            self.words.append('\n')

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'noscript', 'svg'):
            self.skip = max(0, self.skip - 1)
        if tag in ('td', 'th', 'div', 'a', 'span'):
            self.words.append(' ')

    def handle_data(self, data):
        if not self.skip:
            self.words.append(data)


def spreadsheet(data):
    result = set()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for entry in z.infolist():
            if not entry.filename.endswith('.rels'):
                continue
            if entry.file_size > 5_000_000:
                raise ValueError('Planilha inesperada')
            for el in ET.fromstring(z.read(entry)):
                target = el.get('Target', '')
                if not urlsplit(target).path.lower().endswith('.csv'):
                    continue
                target = urljoin(WA, target).replace('http://', 'https://', 1)
                allowed(target)
                name = unquote(urlsplit(target).path).split('/')[-1]
                if not re.fullmatch(r'[A-Za-z][A-Za-z_0-9]*\.csv', name):
                    raise ValueError(name)
                result.add(name[:-4])
    if MINIMUM - result:
        raise ValueError('Tabelas ausentes ou renomeadas: ' + str(sorted(MINIMUM - result)))
    return sorted(result)


def parse(data, name):
    text = data.decode('utf-8-sig')
    if text.lstrip().startswith('<') or not text.strip():
        raise ValueError('Resposta inválida: ' + name)
    if name == 'Last_update':
        return ['value'], [[text.strip().strip('|')]]
    raw = csv.reader(io.StringIO(text, newline=''), delimiter='|', quoting=csv.QUOTE_NONE)
    header = next(raw)
    if header[-1] == '':
        header.pop()
    if len(header) != len(set(header)) or not all(re.fullmatch(r'\w+', x) for x in header):
        raise ValueError('Cabeçalho inválido em ' + name + ': ' + repr(header))
    rows = []
    for i, row in enumerate(raw, 2):
        if not row:
            continue
        if len(row) == len(header) + 1 and row[-1] == '':
            row.pop()
        if len(row) != len(header):
            raise ValueError(f'{name} linha {i}: {len(row)} campos para {len(header)} colunas')
        rows.append(row)
    if not rows and name in {'Factions','Datasheets','Abilities','Source','Stratagems'}:
        raise ValueError('Tabela vazia: ' + name)
    return header, rows


class Capture:
    def __init__(self, directory):
        self.dir = directory
        self.files, self.errors, self.counts = {}, {}, {}

    def fetch(self, path, url):
        b = get(url)
        if path.endswith('.pdf') and (not b.startswith(b'%PDF') or b'%%EOF' not in b[-4096:]):
            raise ValueError('PDF incompleto ou resposta HTML')
        target = self.dir / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b)
        self.files[path] = dict(url=url, bytes=len(b), sha256=digest(b))
        return b

    def export(self):
        page = Page(self.fetch('wah/export.html', CONF['export']).decode('utf8'))
        spec = next((urljoin(CONF['export'], x.replace(' ', '%20')) for x in page.links
                     if '.xlsx' in x.lower()), None)
        if not spec:
            raise ValueError('O Wahapedia mudou a página de exportação')
        names = spreadsheet(self.fetch('wah/Export.xlsx', spec))
        marker = get(WA + 'Last_update.csv')
        for name in names:
            data = self.fetch('csv/' + name + '.csv', WA + name + '.csv')
            try:
                cols, rows = parse(data, name)
                print(name, len(rows), ','.join(cols), flush=True)
                self.counts[name] = len(rows)
                if name == 'Last_update':
                    print('Wahapedia:', rows[0][0][:80])
                if name == 'Factions':
                    print('Facções:', [(x[0],x[1]) for x in rows])
            except ValueError as e:
                self.errors[name] = str(e)
                print('Erro', name, str(e)[:240])
        if self.errors or marker != get(WA + 'Last_update.csv'):
            raise ValueError('Exportação incompleta ou alterada durante a leitura. ' + str(self.errors))
        return names


if __name__ == '__main__':
    session = Capture(STORE / 'preliminar')
    session.export()
    dump(session.dir / 'manifesto.json', session.files)
