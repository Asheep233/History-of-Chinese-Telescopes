from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from hre import flow as f

URL='https://www.sharpstar-optics.com/Products_1/35.html'
PAGE=(f'<link rel="canonical" href="{URL}"><p>FRA500 Parameters</p>'
      '<p>Aperture</p><p>90mm</p><p>Focal length</p><p>500mm</p>'
      '<p>Photographer | FRA500 optical test photo / no catalog facts</p>').encode()


def result(status=200,data=PAGE,mime='text/html'):
    return dict(status=status,outcome='ok',content_type=mime),data


POLICY=result(200,b'User-agent: *\nAllow: /\nCrawl-delay: 10','text/plain')


class Flow(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.db=f.init(self.root)
        self.addCleanup(self.db.close)
        with self.db:
            f.enqueue(self.db,URL,'FRA500','discovered')
        self.sleep=patch('hre.flow.time.sleep').start()
        self.http=patch('hre.flow._result').start()
        self.addCleanup(patch.stopall)

    def job(self):
        return self.db.execute('select status,attempts from jobs').fetchone()

    def test_exact_discovery(self):
        raw=b'<a href="/Products_1/35.html">FRA500</a>'*2+b'<a href="https://other.invalid/Products_1/36.html">FRA500</a><a href="/Products_1/37.html">FRA500C</a>'
        with self.db:
            f.discover(self.db,f.SEED,'hash',raw,'FRA500')
        self.assertEqual(self.db.execute('select count(*) from edges').fetchone()[0],2)
        self.assertEqual(self.db.execute('select count(*) from jobs').fetchone()[0],1)

    def test_bad_parameters(self):
        for s in ['','https://other.invalid','FRA500C','FRA500 --live']:
            with self.assertRaises(f.argparse.ArgumentTypeError):
                f.topic(s)
        with self.assertRaises(ValueError):
            f.send(self.root,self.db,f.ROBOTS,'https://other.invalid/',8,None)
        self.http.assert_not_called()

    def test_durable_and_idempotent(self):
        self.http.side_effect=[POLICY,result()]
        f.run(self.root,self.db,1)
        self.assertGreater(self.sleep.call_args.args[0],9)
        self.assertEqual(self.job(),('done',1))
        self.assertEqual(self.db.execute('select count(*) from evidence').fetchone()[0],1)
        f.run(self.root,self.db,2)
        self.assertEqual(self.http.call_count,2)
        rows=f.report(self.root,self.db)
        self.assertEqual(rows[0]['mm'],[90,500])

    def test_no_network_backoff(self):
        self.http.return_value=({'outcome':'network_error'},None)
        f.run(self.root,self.db,1)
        f.run(self.root,self.db,1)
        self.assertEqual(self.job(),('retry',1))
        self.db.execute('update jobs set due=0')
        f.run(self.root,self.db,1)
        self.assertEqual(self.job(),('failed',2))
        f.run(self.root,self.db,1)
        self.assertEqual(self.http.call_count,2)

    def test_forbidden(self):
        for status in (403,429,401,302):
            with self.subTest(status=status):
                with self.db:
                    self.db.execute("update jobs set status='pending'")
                    self.db.execute("update hosts set blocked=null")
                self.http.reset_mock()
                self.http.side_effect=[POLICY,result(status,None)]
                f.run(self.root,self.db,1)
                f.run(self.root,self.db,1)
                self.assertEqual(self.job()[0],'blocked')
                self.assertEqual(self.http.call_count,2)

    def test_robots_stops(self):
        self.http.return_value=result(200,b'User-agent: *\nDisallow: /','text/plain')
        f.run(self.root,self.db,1)
        f.run(self.root,self.db,1)
        self.assertEqual(self.job(),('blocked',1))
        self.http.assert_called_once()

    def test_captcha(self):
        self.http.side_effect=[POLICY,result(data=b'<title>Captcha</title>')]
        f.run(self.root,self.db,1)
        self.assertEqual(self.job()[0],'blocked')

    def test_interrupt_unknown(self):
        self.http.side_effect=KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            f.run(self.root,self.db,1)
        other=f.init(self.root)
        self.addCleanup(other.close)
        f.run(self.root,other,1)
        self.assertEqual(self.job()[0],'blocked')
        self.http.assert_called_once()

    def test_crash_after_archive(self):
        self.http.side_effect=[POLICY,result()]
        with patch('hre.flow.catalog',side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                f.run(self.root,self.db,1)
        self.assertEqual(self.job()[0],'stored')
        other=f.init(self.root)
        self.addCleanup(other.close)
        f.run(self.root,other,1)
        self.assertEqual(self.job(),('done',1))
        self.assertEqual(self.http.call_count,2)

    def test_snapshot_pending(self):
        pool=self.root/'pool'
        token=f.snapshot(self.root,self.db,pool)
        self.http.side_effect=[POLICY,result()]
        f.run(self.root,self.db,1)
        new=f.snapshot(self.root,self.db,pool)
        self.assertNotEqual(token,new)
        for t,expected in [(token,'pending'),(new,'done')]:
            root=self.root/expected
            f.restore(root,pool,t)
            other=f.init(root)
            self.addCleanup(other.close)
            self.assertEqual(other.execute('select status from jobs').fetchone()[0],expected)
            self.assertEqual(f.snapshot(root,other,pool),t)

    def test_refresh_version_preserves_review(self):
        self.http.side_effect=[POLICY,result(),POLICY,result(data=PAGE.replace(b'90mm',b'91mm'))]
        f.run(self.root,self.db,1)
        old=f.report(self.root,self.db)[0]
        f.check(self.db,old['assertion'],0,'待补证','tester','catalog only')
        f.refresh(self.db,'FRA500')
        self.assertEqual(self.job()[0],'done')
        with patch('hre.flow.time.time',return_value=f.time.time()+86500):
            f.refresh(self.db,'FRA500')
        f.run(self.root,self.db,1)
        rows=f.report(self.root,self.db)
        self.assertEqual(len(rows),2)
        self.assertTrue(all(x['disagree'] and x['other_versions'] for x in rows))
        self.assertEqual({x['state'] for x in rows},{'待审核','待补证'})

    def test_topic_to_discovered(self):
        root=self.root/'fresh'
        root.mkdir()
        other=f.init(root)
        self.addCleanup(other.close)
        f.plan(root,other,'FRA500')
        seed=(f'<link rel="canonical" href="{f.SEED}"><a href="/Products_1/35.html">FRA500</a>'
              '<p>first-come 72mm diameter with a focal length of 400mm</p><p>FRA400</p>').encode()
        self.http.side_effect=[POLICY,result(data=seed),POLICY,result()]
        f.run(root,other,2)
        self.assertEqual(other.execute('select origin,status from jobs order by rowid').fetchall(),
                         [('seed','done'),('discovered','done')])
        self.assertEqual(len(f.report(root,other)),2)

