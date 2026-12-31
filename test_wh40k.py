import unittest
import wh40k as w


class Integrity(unittest.TestCase):
    def test_url(self):
        for url in ['https://wahapedia.ru/wh40k10ed/Source.csv',
                    'https://wahapedia.ru/wh40k11ed/../wh40k10ed/Source.csv',
                    'https://outra.invalid/wh40k11ed/Source.csv']:
            with self.assertRaises(ValueError):
                w.allowed(url)
        self.assertEqual(w.allowed(w.WA), w.WA)

    def test_csv(self):
        c, r = w.parse(b'\xef\xbb\xbfid|name|range|\r\n001|Scout|12"|\r\n002|Test||\r\n', 'Exemplo')
        self.assertEqual(r, [['001', 'Scout', '12"'], ['002', 'Test', '']])
        self.assertEqual(len(c), 3)
        for raw in [b'<html>error', b'id|item|\n1|2|3|', b'id|id|\n1|2|']:
            with self.assertRaises(ValueError):
                w.parse(raw, 'Exemplo')

    def test_sources(self):
        self.assertEqual(11, w.CONF['edition'])
        self.assertEqual(24, len(set(w.CONF['factions'])))
        for url in list(w.CONF['pdfs'].values()) + w.CONF['gw'] + [w.CONF['export'], w.CONF['spec']]:
            w.allowed(url)

    def test_multiple_lines(self):
        cols, rows = w.parse(b'id|text|x|\r\n001|abc\ndef|z|\r\n', 'Exemplo')
        self.assertEqual(rows,[['001', 'abc\ndef', 'z']])
        with self.assertRaises(ValueError):
            w.parse(b'id|text|x|\n001|abc|','Exemplo')

    def test_catalog(self):
        import tempfile
        with tempfile.TemporaryDirectory() as name:
            folder = w.Path(name)
            w.dump(folder/'manifesto.json',dict(edition=11,captura='test',arquivos={},
                        tabelas={'Datasheets':1},pendencias={}))
            db = w.sqlite3.connect(':memory:')
            db.row_factory = w.sqlite3.Row
            db.executescript("""
                CREATE TABLE Source AS SELECT 's' id, 'Book' name, '11' edition;
                CREATE TABLE Last_update AS SELECT 'data' last_update;
                CREATE TABLE Factions AS SELECT 'f' id, 'Example' name;
                CREATE TABLE Datasheets AS SELECT '0001' id,'f' faction_id,'s' source_id,
                    'Unit' name,'Texto narrativo privado' legend,'0' virtual,'https://wahapedia.ru/wh40k11ed/abc' link;
            """)
            w.catalog(db, folder, folder/'indice')
            self.assertIn('Book | 11', (folder/'indice/f.md').read_text('utf8'))
            self.assertNotIn('Texto narrativo privado', (folder/'indice/f.md').read_text('utf8'))
            db.close()

    def test_archive_excluded(self):
        import contextlib
        db = w.sqlite3.connect(':memory:')
        db.executescript("""
            CREATE TABLE registros(tabela,linha,dados,busca);
            CREATE TABLE trechos(fonte,pos,corpo,busca);
            INSERT INTO trechos VALUES('gw-revisar-teste',1,'Antigo','antigo');
        """)
        with self.assertRaises(ValueError):
            w.search(db,'antigo',1,'')
        with contextlib.redirect_stdout(w.io.StringIO()) as out:
            w.search(db,'antigo',1,'revisar')
        self.assertIn('gw-revisar-teste',out.getvalue())
        db.close()
