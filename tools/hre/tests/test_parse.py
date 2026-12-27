import unittest

from hre.parse import canonical_url, parse_html


class ParseTests(unittest.TestCase):
    def test_canonical(self):
        self.assertEqual(canonical_url('HTTPS://EXAMPLE.invalid:443/?id=3&utm_source=x&id=7&x=%2F#p'), 'https://example.invalid/?id=3&id=7&x=%2F')
        for url in ('file:///example', 'https://user@example.invalid', 'https://bad name.invalid'):
            with self.assertRaises(ValueError):
                canonical_url(url)

    def test_legacy_and_provenance(self):
        raw = ('<head><meta charset="gb18030"><title>历史</title></head><nav>导航</nav>'
               '<article>正文<blockquote>旧帖</blockquote><a href="/page?t=1#p3">新帖</a>'
               '<img src="/x.pdf"><a href="https://other.invalid/">外链</a></article>').encode('gb18030')
        result = parse_html(raw, 'https://forum.invalid/start')
        self.assertEqual(result['title'], '历史')
        self.assertIn('[引用] 旧帖', result['text'])
        self.assertNotIn('导航', result['text'])
        self.assertEqual([l['kind'] for l in result['links']], ['page', 'asset', 'external'])
        self.assertEqual(result['links'][0]['fragment'], 'p3')

    def test_utf8_unclosed_anchor(self):
        out = parse_html('<p>新记录</p><a href="next">新页'.encode(), 'https://example.invalid/old/')
        self.assertEqual(out['encoding'], 'utf-8')
        self.assertEqual(out['links'][0]['label'], '新页')
        self.assertEqual(out['links'][0]['url'], 'https://example.invalid/old/next')
