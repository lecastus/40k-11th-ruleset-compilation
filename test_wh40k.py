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
