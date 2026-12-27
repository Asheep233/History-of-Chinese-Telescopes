import unittest
from io import BytesIO
from hre.fragments import fragments
from hre.sources import allowed,normalize,crosslinks,TARGETS


class Formats(unittest.TestCase):
    def test_forum(self):
        raw=b'<article data-post-id="abc" data-floor="7"><time datetime="2021-06-03"></time><div class="post-body">FRA400<blockquote>FRA600</blockquote><a download href="/manual.pdf">PDF</a><a class="attachment" href="javascript:void()">x</a></div></article>'
        x,=fragments(raw,'forum','https://fixture.invalid/post')
        self.assertEqual((x['floor'],x['precision'],x['post_key']),('7','day','abc'))
        self.assertNotIn('FRA600',x['text'])
        self.assertEqual(len(x['attachments']),1)
        self.assertEqual(x['attachments'][0]['post'],'abc')

    def test_pdf_attachment(self):
        from pypdf import PdfWriter
        from pypdf.generic import DictionaryObject,NameObject,DecodedStreamObject
        doc=PdfWriter()
        doc.add_blank_page(width=300,height=300)
        p=doc.add_blank_page(width=300,height=300)
        font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),
                               NameObject('/BaseFont'):NameObject('/Helvetica')})
        p[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):font})})
        stream=DecodedStreamObject()
        stream.set_data(b'BT /F1 12 Tf 10 200 Td (Askar FRA400) Tj ET')
        p[NameObject('/Contents')]=doc._add_object(stream)
        buf=BytesIO()
        doc.write(buf)
        data=buf.getvalue()
        a,b=fragments(data,'pdf',parent='post:abc')
        self.assertTrue(a['needs_ocr'])
        self.assertIn('FRA400',b['text'])
        self.assertEqual(b['page'],2)
        ref,=fragments(data,'attachment',parent='post:abc')
        self.assertEqual((ref['sha'],ref['parent']),(b['sha'],'post:abc'))

    def test_registry(self):
        for url in ['https://www.astroshop.eu.evil.invalid/telescopes/askar-fra400/p,1',
                    'https://www.astroshop.eu/../login','http://www.highpointscientific.com/askar-fra400']:
            self.assertFalse(allowed(url))
        raw=b'<a href="https://www.astroshop.eu/telescopes/askar-fra400/p,1?affiliate_id=2">FRA400</a>'
        self.assertEqual(len(list(crosslinks(TARGETS['urban'],raw,'FRA400'))),1)
        self.assertFalse(list(crosslinks(TARGETS['urban'],raw.replace(b'affiliate_id',b'unknown'),'FRA400')))

    def test_aliases(self):
        for q in ('阿斯卡折射镜 FRA 400','Askar FRA400','Askar FRA-400 Refraktor'):
            self.assertEqual(normalize(q),'FRA400')

    def test_external_and_block_scope(self):
        import tempfile
        from pathlib import Path
        from hre import flow
        with tempfile.TemporaryDirectory() as tmp:
            db=flow.init(Path(tmp))
            try:
                raw=(b'<a href="https://www.astroshop.eu/telescopes/askar-fra400/p,1">a</a>'
                     b'<a href="https://www.highpointscientific.com/askar-fra400">b</a>')
                with db:
                    for _ in range(2):
                        flow.discover_external(db,TARGETS['urban'],'hash',raw,'FRA400')
                    flow.stop(db,'http_403','www.astroshop.eu')
                self.assertEqual(db.execute('select status from jobs order by rowid').fetchall(),
                                 [('blocked',),('pending',)])
                self.assertEqual(db.execute('select count(*) from edges').fetchone()[0],2)
            finally:
                db.close()

    def test_dealer_and_index(self):
        from hre import flow
        import sqlite3
        url='https://www.highpointscientific.com/askar-fra400'
        raw=(b'<h1>Askar FRA400</h1><p>Accessory 35 mm</p><table>'
             b'<tr><th>Telescope Aperture</th><td>72 mm</td></tr>'
             b'<tr><th>Focal Length (mm)</th><td>400 mm</td></tr></table>')
        rows=list(flow.dealer(url,'FRA400',raw))
        self.assertEqual(rows[1]['mm'],[72,400])
        self.assertEqual(len(rows[1]['refs']),3)
        self.assertFalse(list(flow.dealer(url,'FRA400',raw.replace(b'FRA400',b'FRA400C'))))
        for x in rows:
            x.update(related=[],other_versions=[])
        db=sqlite3.connect(':memory:')
        try:
            flow.index(db,rows)
            for query in ['阿斯卡 FRA400','Askar FRA-400 Refraktor','Askar FRA 400']:
                self.assertEqual(len(flow.search_rows(db,query)),2)
            self.assertFalse(flow.search_rows(db,'FRA400C'))
        finally:
            db.close()

