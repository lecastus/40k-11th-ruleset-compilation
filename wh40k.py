"""Acervo pessoal de Warhammer 40,000 11e. Python 3.10+, sem pip."""
from concurrent.futures import ThreadPoolExecutor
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
            with build_opener(Redirects).open(req, timeout=15 if url==CONF['export'] else 45) as res:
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
    raw = csv.reader(io.StringIO(text, newline=''), delimiter='|', quoting=csv.QUOTE_NONE)
    header = next(raw)
    terminal = header[-1] == ''
    if terminal:
        header.pop()
    if len(header) != len(set(header)) or not all(re.fullmatch(r'\w+', x) for x in header):
        raise ValueError('Cabeçalho inválido em ' + name + ': ' + repr(header))
    rows = []
    pending = []
    for i, row in enumerate(raw, 2):
        if not row and not pending:
            continue
        if pending:
            row = pending[:-1]+[pending[-1]+'\n'+(row[0] if row else '')]+row[1:]
        if len(row) < len(header)+int(terminal):
            pending = row
            continue
        pending = []
        if len(row) == len(header) + 1 and row[-1] == '':
            row.pop()
        if len(row) != len(header):
            raise ValueError(f'{name} linha {i}: {len(row)} campos para {len(header)} colunas')
        rows.append(row)
    if pending:
        raise ValueError(f'{name} registro final incompleto, {len(pending)} campos')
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
        def download(name):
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
        with ThreadPoolExecutor(2) as pool:
            list(pool.map(download, names))
        if self.errors or marker != get(WA + 'Last_update.csv'):
            raise ValueError('Exportação incompleta ou alterada durante a leitura. ' + str(self.errors))
        return names


    def documents(self):
        pdfs = {v: k for k, v in CONF['pdfs'].items()}
        targets = {'gw-' + str(i): u for i,u in enumerate(CONF['gw'])}
        targets.update({x or 'appendix': WA+'the-rules/'+(x+'/' if x else '') for x in CONF['rules']})
        targets.update({x: WA+'factions/'+x+'/' for x in CONF['factions']})
        targets['unbound-adversaries'] = WA+'factions/unbound-adversaries/'
        def download_page(item):
            key, url = item
            try:
                b = self.fetch('html/' + key + '.html', url)
                page = Page(b.decode('utf8'))
                if len(page.text) < 400 or ('wahapedia.ru' in url and not re.search(r'11(?:th)?\s+edition|wh40k11ed/', b.decode('utf8'), re.I)):
                    raise ValueError('Conteúdo dinâmico ou edição não confirmada')
                write(self.dir/'texto'/(key + '.txt'), page.text)
                for link in page.links:
                    u = urljoin(url, link).split('#')[0].split('?')[0].replace(' ', '%20')
                    if u.startswith(GW+'eng_') and u.endswith('.pdf') and re.search(
                            r'core_rules|faction_pack|universal_rules|event_companion|munitorum|balance_dataslate', u):
                        if unquote(u) not in {unquote(v) for v in list(pdfs)}:
                            pdfs[u] = 'revisar-' + digest(u.encode())[:12]
            except Exception as e:
                self.errors[key] = str(e)
        with ThreadPoolExecutor(2) as pool:
            list(pool.map(download_page, targets.items()))
        print("Documentos GW detectados:", len(pdfs), flush=True)
        def download_pdf(item):
            url, key = item
            pdf = 'pdf/'+key+'.pdf'
            try:
                self.fetch(pdf, url)
                if shutil.which('pdftotext'):
                    target = self.dir/'texto'/('gw-'+key+'.txt')
                    target.parent.mkdir(exist_ok=True)
                    subprocess.run(['pdftotext','-layout',str(self.dir/pdf),str(target)],
                                   timeout=50, check=True, stderr=subprocess.DEVNULL)
            except Exception as e:
                self.errors[key] = str(e)
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(download_pdf, sorted(pdfs.items())))
        print('Documentos:', len(pdfs), 'PDFs previstos.', 'Pendências:', self.errors, flush=True)


def normalize(text):
    s = unicodedata.normalize('NFKD', text.casefold())
    return ' '.join(re.sub(r'[^a-z0-9 ]', '', s.replace('-', ' ')).split())


def plain(text):
    return ' '.join(html.unescape(re.sub(r'<[^>]*>', ' ', text)).split())


def tabular(directory):
    for path in sorted((directory/'csv').glob('*.csv')):
        header, rows = parse(path.read_bytes(), path.stem)
        yield path.stem, header, rows


def index(directory, target=None):
    db = sqlite3.connect(target or directory/'consulta.sqlite')
    db.execute('CREATE TABLE trechos (fonte TEXT, pos INTEGER, corpo TEXT, busca TEXT)')
    db.execute('CREATE TABLE registros (tabela TEXT, linha INTEGER, dados TEXT, busca TEXT)')
    for name, cols, rows in tabular(directory):
        if not re.fullmatch(r'\w+', name):
            raise ValueError(name)
        db.execute(f'CREATE TABLE "{name}" (' + ','.join(f'"{k}" TEXT' for k in cols) + ')')
        db.executemany(f'INSERT INTO "{name}" VALUES ('+','.join('?' for _ in cols)+')', rows)
        for k in cols:
            if k.endswith('_id') or k == 'id':
                db.execute(f'CREATE INDEX "ix_{name}_{k}" ON "{name}" ("{k}")')
        db.executemany('INSERT INTO registros VALUES(?,?,?,?)', (
            (name,i,json.dumps(dict(zip(cols,row)),ensure_ascii=False),normalize(plain(' '.join(row))))
            for i,row in enumerate(rows,2)))
    for p in sorted((directory/'texto').glob('*.txt')):
        content = p.read_text('utf8', errors='replace')
        chunks = content.split('\f') if (directory/'pdf'/(p.stem[3:]+'.pdf')).exists() else content.splitlines()
        db.executemany('INSERT INTO trechos VALUES(?,?,?,?)', (
            (p.stem, n, s.strip(), normalize(s)) for n,s in enumerate(chunks,1) if s.strip()))
    db.commit()
    db.close()



def current():
    pointer = STORE/'ATUAL'
    name = pointer.read_text('utf8').strip()
    if not re.fullmatch(r'[0-9]{8}T[0-9]{12}Z',name):
        raise ValueError('Ponteiro inválido')
    return STORE/name


def verify(directory):
    meta = json.loads((directory/'manifesto.json').read_text('utf8'))
    if meta['edition'] != 11 or MINIMUM - set(meta['tabelas']):
        raise ValueError('Acervo incompleto ou edição errada')
    for rel, info in meta['arquivos'].items():
        p = directory / rel
        if not p.resolve().is_relative_to(directory.resolve()) or digest(p.read_bytes()) != info['sha256']:
            raise ValueError('Arquivo ausente ou alterado: '+rel)
    db = sqlite3.connect(directory/'consulta.sqlite')
    if db.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
        raise ValueError('Índice inválido')
    for name, count in meta['tabelas'].items():
        if not re.fullmatch(r'\w+',name) or db.execute(f'SELECT count(*) FROM "{name}"').fetchone()[0] != count:
            raise ValueError('Contagem divergente: '+name)
    db.close()
    print('Edição',meta['edition'],directory.name,'|',len(meta['tabelas']),'tabelas |',
          meta['tabelas']['Datasheets'],'fichas | pendências:',list(meta['pendencias']))
    return meta


def update(force=False):
    previous = {}
    if (STORE/'ATUAL').exists():
        previous = verify(current())
    now = dt.datetime.now(dt.timezone.utc)
    key = now.strftime('%Y%m%dT%H%M%S%fZ')
    folder = STORE / key
    folder.mkdir(parents=True,exist_ok=False)
    capture = Capture(folder)
    capture.export()
    capture.documents()
    if set(capture.errors) & MINIMUM:
        raise ValueError(str(capture.errors))
    index(folder)
    old = previous.get('arquivos',{})
    changed = sorted(x for x in old.keys() | capture.files.keys()
                     if old.get(x,{}).get('sha256') != capture.files.get(x,{}).get('sha256'))
    missing = sorted(set(old) - set(capture.files))
    lost = [k for k,n in previous.get('tabelas',{}).items() if capture.counts.get(k,0) < n * .8]
    meta = dict(edition=11, captura=now.isoformat(), arquivos=capture.files,
                tabelas=capture.counts, pendencias=capture.errors, alterados=changed,
                ausentes=missing, quedas=lost, vigencia='Verificar na GW antes de arbitrar')
    dump(folder/'manifesto.json',meta)
    verify(folder)
    print('Alterados:',len(changed),'| ausentes:',missing,'| quedas >20%:',lost)
    if (missing or lost) and not force:
        raise ValueError('ATUAL preservado. Conferir manifesto e repetir com --aceitar-reducao se adequado.')
    pointer = STORE / (key+'.tmp')
    write(pointer,key+'\n')
    os.replace(pointer,STORE/'ATUAL')
    return folder



def search(db, term, limit, source):
    query = normalize(term)
    if not query:
        raise ValueError('Informe uma palavra ou seção em inglês')
    found = 0
    for table,cols in [('trechos','fonte,pos,corpo'),('registros','tabela,linha,dados')]:
        src = cols.split(',')[0]
        # A pasta revisar contém PDFs antigos e candidatos sem vigência confirmada.
        archive = "" if "revisar" in source.lower() else f" AND {src} NOT LIKE 'gw-revisar-%'"
        sql = f"""SELECT {cols} FROM {table} WHERE instr(busca,?) AND instr(lower({src}),?){archive}
                   ORDER BY CASE WHEN {src} LIKE 'gw-%' THEN 0 ELSE 1 END, length(busca) LIMIT ?"""
        for key, n, body in db.execute(sql,(query,source.lower(),limit)):
            found += 1
            body = plain(body)
            start = max(0,body.lower().find(term.lower())-130)
            print(f'[{key} @ {n}]',body[start:start+480])


    if not found:
        raise ValueError('Nenhum trecho para a busca e a fonte indicadas.')


def select(db, table, key, value):
    return list(db.execute(f'SELECT * FROM "{table}" WHERE "{key}"=?',(value,)))


def show(title, rows):
    if rows:
        print('\n--',title)
        for row in rows:
            print(' | '.join(k+'='+plain(v) for k,v in dict(row).items() if v))


def matches(db, table, query):
    allrows = list(db.execute(f'SELECT * FROM "{table}" ORDER BY name'))
    term = normalize(query)
    exact = [r for r in allrows if r['id']==query or normalize(r['name'])==term]
    return exact or [r for r in allrows if term in normalize(r['name'])]


def query_unit(db, query):
    rows = matches(db,'Datasheets',query)
    if len(rows)!=1:
        if not rows:
            raise ValueError('Ficha não localizada. Tente um fragmento em inglês ou buscar.')
        for r in rows:
            print(r['id'],r['faction_id'],r['name'])
        return
    sheet = rows[0]
    show('Datasheets',rows)
    show('Factions',select(db,'Factions','id',sheet['faction_id']))
    source = select(db,'Source','id',sheet['source_id'])
    show('Source',source)
    if not source or any(r['edition'] != '11' or 'legend' in (r['name']+' '+r['type']).lower() for r in source):
        print('ATENÇÃO: verificar publicação de origem, adaptação e elegibilidade no evento.')
    links = {'ability_id':'Abilities','stratagem_id':'Stratagems','enhancement_id':'Enhancements',
             'detachment_ability_id':'Detachment_abilities'}
    for (table,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name GLOB 'Datasheets_*' ORDER BY name"):
        fields = {x[1] for x in db.execute(f'PRAGMA table_info("{table}")')}
        keys = fields & {'datasheet_id','leader_id','attached_id','bodyguard_id','support_id'}
        if not keys:
            continue
        related = list(db.execute('SELECT * FROM "'+table+'" WHERE ' + ' OR '.join('"'+k+'"=?' for k in sorted(keys)),
                                  [sheet['id']]*len(keys)))
        show(table,related)
        for k in fields & links.keys():
            for uid in sorted({r[k] for r in related if r[k]}):
                show(links[k],select(db,links[k],'id',uid))
        if table=='Datasheets_leader':
            for uid in sorted({r[k] for k in keys for r in related if r[k] and r[k]!=sheet['id']}):
                for linked in select(db,'Datasheets','id',uid):
                    print('Vínculo',uid,linked['name'])



def catalog(db, directory, dest):
    """Índice público de nomes, URLs e cobertura. Não inclui texto de regras."""
    meta = json.loads((directory/'manifesto.json').read_text('utf8'))
    src = {r['id']:dict(r) for r in db.execute('SELECT * FROM Source')}
    report = ['# Índice das unidades','',
              'Fonte [Wahapedia 11ed]('+CONF['export']+'). Exportação de '+
              db.execute('SELECT * FROM Last_update').fetchone()[0]+'.','',
              'Cada linha indica a ficha e a edição da obra original. Uma obra antiga pode ter sido adaptada. '
              'Verifique as atualizações da GW e o regulamento antes de confirmar elegibilidade. '
              'Os números incluem material alternativo, variantes e Legends.','',
              '| Facção | Fichas |','|---|---:|']
    total = 0
    for faction in db.execute('SELECT * FROM Factions ORDER BY name'):
        fid, title = faction['id'], faction['name']
        if not re.fullmatch('[A-Za-z0-9_-]+',fid):
            raise ValueError(fid)
        units = list(db.execute('SELECT * FROM Datasheets WHERE faction_id=? ORDER BY name,id',(fid,)))
        report.append(f'| [{title}]({fid}.md) | {len(units)} |')
        total += len(units)
        lines = ['# '+title,'','[Todas as facções](README.md) · [Análise](../docs/faccoes.md)','',
                 'Valores brutos da exportação. Verifique a vigência antes de usar uma ficha.','',
                 '| ID | Ficha | Obra de origem | Edição | Virtual |',
                 '|---|---|---|---|---|']
        for r in units:
            source = src.get(r['source_id'],{})
            name = plain(r['name']).replace('|','/').replace('[','(').replace(']',')')
            link = r['link'].replace('http://','https://',1).replace(' ','%20')
            if link.startswith('/wh40k11ed/'):
                link = urljoin(WA,link)
            if re.match(r'^https://(?:www\.)?wahapedia\.ru/wh40k11ed/',link):
                name = '['+name+']('+link.replace('(','%28').replace(')','%29')+')'
            else:
                name += ' (revisar link)'
            fields = [r['id'],name,plain(source.get('name','?')),source.get('edition','?'),
                      r['virtual'] or '—']
            lines.append('| '+' | '.join(fields)+' |')
        write(dest/(fid+'.md'),'\n'.join(lines)+'\n')
    if total != meta['tabelas']['Datasheets']:
        raise ValueError('Fichas sem facção: '+str(meta['tabelas']['Datasheets']-total))
    report += [f'| **Total bruto** | **{total}** |','','## Tabelas','','| Tabela | Registros |','|---|---:|']
    report.extend(f'| {k} | {v} |' for k,v in sorted(meta['tabelas'].items()))
    report += ['','## Documentos consultáveis','','[Manifesto de arquivos e hashes](fontes.json)','',
               'Pendências de coleta nesta execução: '+(', '.join(meta['pendencias']) or 'nenhuma')+'.']
    write(dest/'README.md','\n'.join(report)+'\n')
    dump(dest/'fontes.json',{k:dict(sorted(meta[k].items())) if isinstance(meta[k],dict) else meta[k]
                             for k in ('edition','captura','arquivos','tabelas','pendencias')})
    print('Indexadas',total,'fichas. Marcadores de origem:',
          [tuple(r) for r in db.execute('SELECT virtual,count(*) FROM Datasheets GROUP BY 1')])
    print('Links 11ed:',db.execute("SELECT count(*) FROM Datasheets WHERE link LIKE '%/wh40k11ed/%'").fetchone()[0])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('cmd',choices=['atualizar','verificar','ficha','faccao','buscar','catalogar','reindexar'])
    ap.add_argument('termo',nargs='?',default='')
    ap.add_argument('--fonte',default='')
    ap.add_argument('--limite',type=int,default=12)
    ap.add_argument('--aceitar-reducao',action='store_true')
    args = ap.parse_args()
    if args.cmd=='atualizar':
        update(args.aceitar_reducao)
        return
    directory = current()
    if args.cmd=='reindexar':
        temp = directory / 'nova.sqlite'
        temp.unlink(missing_ok=True)
        index(directory,temp)
        os.replace(temp,directory/'consulta.sqlite')
    if args.cmd in ('verificar','reindexar'):
        verify(directory)
        return
    db = sqlite3.connect((directory/'consulta.sqlite').as_uri()+'?mode=ro',uri=True)
    db.row_factory = sqlite3.Row
    if args.cmd=='catalogar':
        verify(directory)
        catalog(db,directory,ROOT/'indice')
    else:
        if not args.termo.strip():
            ap.error('Informe nome, palavra-chave ou identificador')
        print('Captura:',directory.name,'| Confira edição da fonte, Legends e vigência GW.')
        if args.cmd=='buscar':
            search(db,args.termo,max(1,args.limite),args.fonte)
        elif args.cmd=='ficha':
            query_unit(db,args.termo)
        else:
            rows = matches(db,'Factions',args.termo)
            if not rows:
                raise ValueError('Facção desconhecida')
            show('Factions',rows)
            for r in rows:
                show('Detachments',select(db,'Detachments','faction_id',r['id']))
                for u in select(db,'Datasheets','faction_id',r['id']):
                    print(u['id'],u['name'],'source_id='+u['source_id'],u['link'])
    db.close()


if __name__=='__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    main()
