import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from hre import flow,vault,watch


class Candidate(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.db=flow.init(self.root)
        self.addCleanup(self.db.close)

    def test_fragments_backup_and_search(self):
        raw=b'<article data-post-id="6" data-floor="8"><div class="post-body">FRA500</div></article>'
        with self.db:
            for _ in range(2):
                vault.ingest(self.root,self.db,raw,'forum','https://fixture.invalid/thread')
            vault.ingest(self.root,self.db,b'attachment','attachment','x','post:6')
        pool=self.root/'pool'
        token=flow.snapshot(self.root,self.db,pool)
        other=self.root/'copy'
        flow.restore(other,pool,token)
        db=flow.init(other)
        self.addCleanup(db.close)
        self.assertEqual(db.execute('select count(*) from pieces').fetchone()[0],2)
        self.assertEqual(db.execute("select count(*) from piece_index where piece_index match 'FRA500'").fetchone()[0],1)
        self.assertEqual(flow.snapshot(other,db,pool),token)

    def test_staging(self):
        row=dict(state='待审核',url=flow.PDF_URL,assertion='id',quote='private',actor='private')
        self.assertEqual(vault.public_queue(self.root,[row]),0)
        row.update(state='公开候审')
        self.assertEqual(vault.public_queue(self.root,[row]),1)
        data=json.loads((self.root/'public-candidates/links.jsonl').read_text())
        self.assertEqual(set(data),{'id','url'})
        row.update(url='https://unlisted.invalid/')
        self.assertFalse(vault.public_queue(self.root,[row]))

    def test_pdf_no_claim_from_other_file(self):
        from pypdf import PdfWriter
        from io import BytesIO
        doc=PdfWriter()
        doc.add_blank_page(width=100,height=100)
        buf=BytesIO()
        doc.write(buf)
        vault.ingest(self.root,self.db,buf.getvalue(),'pdf',flow.PDF_URL)
        self.assertFalse(self.db.execute('SELECT * FROM evidence').fetchall())

    def test_stop(self):
        (self.root/'STOP').touch()
        with patch('hre.watch.subprocess.run') as child:
            watch.supervise(self.root,2,1,1,0,False,128,1)
            child.assert_not_called()

    def test_disk_guard(self):
        with patch('hre.watch.shutil.disk_usage') as space:
            space.return_value.free=1
            self.assertEqual(watch.supervise(self.root,2,1,1,0,False,128,1),1)

