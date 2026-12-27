import unittest
import tempfile
from pathlib import Path
from hre.industry import parse, candidates, build, audit, TARGETS, BlobStore
from hre.industry_fetch import fetch
import json


def fixture(text, aside='', url=TARGETS['history']):
    return (f'<link rel="canonical" href="{url}"><h1>History</h1>'
            f'<div class="elementor-widget-theme-post-content"><p>{text}</p></div>'
            f'<aside>{aside}</aside>').encode()


sentence='In 2023, we brought a 3D-printed prototype to NEAF. The first Seestar S50 units began shipping that September.'


class Industry(unittest.TestCase):
    def test_temporal_context(self):
        d,_ = parse(TARGETS['history'],fixture(sentence))
        c, = candidates(d)
        self.assertEqual((c['date'],c['model']),('2023-09','S50'))
        self.assertIsNone(d['published'])

    def test_false_matches(self):
        for text in [sentence.replace('S50','S50 Pro'),sentence.split('. ')[1], 'S50 listed 2023']:
            d,_ = parse(TARGETS['history'],fixture(text,sentence))
            self.assertEqual(list(candidates(d)),[])

    def test_leads(self):
        d,leads=parse(TARGETS['history'],fixture('Test <a href="https://a.invalid/x.pdf">manual</a>'
             '<a href="javascript:alert(1)">Seestar S50</a>'))
        self.assertEqual(len(leads),1)
        self.assertTrue(leads[0]['external'])

    def test_host_stop(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            (root/'events.jsonl').write_text(json.dumps(dict(host='www.zwoastro.com',stop=True)))
            with self.assertRaisesRegex(ValueError,'site stopped'):
                fetch(root,'zwo')

    def test_versions(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            def add(raw):
                h=BlobStore(root/'objects').put(raw)
                with (root/'events.jsonl').open('a') as f:
                    print(json.dumps(dict(blob=h,content_type='text/html',url=TARGETS['history'],stop=False)),file=f)
            add(fixture(sentence))
            add(fixture(sentence,'sidebar 2'))
            add(fixture(sentence,'sidebar 2'))
            self.assertEqual(build(root),dict(documents=1,originals=2,leads=0,statements=1))
            self.assertEqual(len(audit(root,'S50')),2)
            self.assertFalse(audit(root,'S50 Pro'))
            add(fixture(sentence.replace('2023','2024')))
            self.assertEqual(build(root)['documents'],2)

    def test_plan_is_not_delivery(self):
        doc = dict(origin='AstroBackyard',version='x',paragraphs=['Seestar S50 Pro',
            'The preorder price is $899 USD beginning August 25, 2026. Customer orders are scheduled to begin shipping in September.'])
        price,plan=candidates(doc)
        self.assertEqual((price['date'],price['price_usd']),('2026-08-25',899))
        self.assertEqual((plan['action'],plan['date']),('计划发货','2026-09'))
        self.assertNotEqual(plan['event'],price['event'])
        doc['paragraphs'][0]='Seestar S50'
        self.assertFalse(list(candidates(doc)))

