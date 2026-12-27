import json
import tempfile
import unittest
from pathlib import Path
from hre.research import connect, rebuild, search, export, URL, PAGE, BlobStore
from hre.snapshot import backup, restore


class Research(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = connect(self.root)
        self.addCleanup(self.db.close)
        self.blobs = BlobStore(self.root/'objects')
        self.add('2009')

    def add(self,year):
        item = dict(ID='heic2607d',ReferenceURL=PAGE,Title='测试',
                    Description=f'1999. Hubble received a new imaging instrument in {year}, the Wide Field Camera 3.')
        sha = self.blobs.put(json.dumps(dict(Collections=[item])).encode())
        with (self.root/'events.jsonl').open('a') as f:
            print(json.dumps(dict(url=URL,blob=sha,content_type='application/json')),file=f)

    def test_replay(self):
        self.add('2009')
        for _ in range(2):
            self.assertEqual(rebuild(self.root,self.db),dict(records=1,claims=1))
        self.assertEqual(len(search(self.db,'广域相机3 2009')),1)
        self.assertEqual(search(self.db,'ACS'),[])
        with self.assertRaises(ValueError):
            search(self.db,'*')

    def test_conflict(self):
        self.add('2010')
        rebuild(self.root,self.db)
        self.assertEqual(export(self.db,self.root),2)
        rows = (self.root/'review/claims.jsonl').read_text(encoding='utf8').splitlines()
        self.assertEqual([json.loads(x)['state'] for x in rows],['冲突']*2)

    def test_increment(self):
        pool = self.root/'pool'
        old = backup(self.root,pool)
        self.add('2010')
        new = backup(self.root,pool)
        self.assertEqual(restore(pool,old,self.root/'one')['records'],1)
        self.assertEqual(restore(pool,new,self.root/'two')['records'],2)
        with self.assertRaises(FileExistsError):
            restore(pool,new,self.root/'two')

    def test_replacement_is_separate(self):
        item = dict(ID='x',ReferenceURL='https://esahubble.org/images/x/',
                    Description='<a>Wide Field Camera 3</a>, which replaced WFPC2 in 2009')
        h = self.blobs.put(json.dumps(dict(Collections=[item])).encode())
        with (self.root/'events.jsonl').open('a') as f:
            print(json.dumps(dict(url=URL,blob=h,content_type='application/json')),file=f)
        rebuild(self.root,self.db)
        self.assertEqual(self.db.execute('SELECT count(distinct event) FROM claims').fetchone()[0],2)
        self.assertEqual(len(search(self.db,'WFC3 2009')),2)
