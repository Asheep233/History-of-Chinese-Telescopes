import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3
import unittest
from hre.refractors import (TARGETS,MODEL,connect,build,report,check,
                             BlobStore,snapshot,recover)


class RefractorTests(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.db=connect(self.root)
        self.addCleanup(self.db.close)
        self.add()
        build(self.root,self.db)
        self.id=report(self.root,self.db)[0]['assertion']

    def add(self,mm=72,extra='',mirror=False):
        url=TARGETS['cosmos' if mirror else 'fra']
        section=f'<p>first-come FRA400 {mm}mm diameter with a focal length of 400mm. Order placed!</p><p>FRA400 telescope</p>'
        raw=(f'<link rel="canonical" href="{url}"><h1>折射镜</h1>'+extra+section*2).encode()
        h=BlobStore(self.root/'objects').put(raw)
        with (self.root/'events.jsonl').open('a') as f:
            print(json.dumps(dict(blob=h,url=url)),file=f)

    def test_model(self):
        for x in ['FRA400C','FRA400 Pro','FPA400','FRA4000']:
            self.assertFalse(MODEL.search(x))
        self.assertTrue(MODEL.search('Askar FRA400 f/5.6'))

    def test_replay_and_offsets(self):
        self.add()
        self.add(extra='<aside>边栏变化</aside>')
        build(self.root,self.db)
        row,=report(self.root,self.db)
        self.assertEqual(len(row['locations']),4)
        self.assertEqual(row['mm'],[72,400])

    def test_versions(self):
        check(self.db,self.id,0,'待补证','test','need original')
        self.add(73)
        build(self.root,self.db)
        rows=report(self.root,self.db)
        self.assertEqual(sorted(len(x['disagree']) for x in rows),[1,1])
        self.assertTrue(all(x['other_versions'] for x in rows))
        self.assertEqual({x['state'] for x in rows},{'待补证','待审核'})

    def test_mirror(self):
        self.add(mirror=True)
        build(self.root,self.db)
        rows=[x for x in report(self.root,self.db) if x['action']=='规格']
        self.assertEqual(len(rows),2)
        self.assertEqual(rows[0]['same_text'],rows[1]['same_text'])
        self.assertEqual(rows[0]['related'],[rows[1]['assertion']])

    def test_revision(self):
        for state in ['总编批准','公开候审','冲突']:
            with self.assertRaises(ValueError):
                check(self.db,self.id,0,state,'test','reject')
        check(self.db,self.id,0,'冲突','test','mismatch','other:1')
        with self.assertRaises(ValueError):
            check(self.db,self.id,0,'待审核','test','stale')
        check(self.db,self.id,1,'已复核','test','resolved')
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute('DELETE FROM checks')
        self.db.rollback()
        self.assertEqual(len(report(self.root,self.db)[0]['history']),2)

    def test_snapshot(self):
        pool=self.root/'pool'
        old=snapshot(self.root,pool,self.db)
        check(self.db,self.id,0,'待补证','test','need original')
        new=snapshot(self.root,pool,self.db)
        self.assertNotEqual(new,old)
        for token,n in [(old,0),(new,1)]:
            target=self.root/str(n)
            recover(target,pool,token)
            self.assertEqual(len(json.loads((target/'review.jsonl').read_text(encoding='utf8'))['history']),n)
            with self.assertRaises(FileExistsError):
                recover(target,pool,token)

    def test_corruption(self):
        row=report(self.root,self.db)[0]
        path=BlobStore(self.root/'objects')._path(row['locations'][0]['sha'])
        path.write_bytes(b'broken')
        with self.assertRaises(ValueError):
            report(self.root,self.db)

