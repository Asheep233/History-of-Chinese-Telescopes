"""Bounded, serial public manufacturer sample. No redirect or retry."""
import argparse
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib import request
from urllib.parse import urlsplit
from .archive import BlobStore
from .astronomy_probe import AGENT, robots_rule
from .http_probe import NoRedirect, _result

TARGETS = {
    'cosmos':'https://cosgrovescosmos.com/astrogear/askar-fpa400-ver1',
    'urban':'https://urbanastrophotography.com/review-askar-fra400-f-5-6-quintuplet-apo-astrograph/',
    'agena':'https://agenaastro.com/articles/product-types/telescopes/review-askar-72mm-f56-quintuplet-petzval-flat-field-astrograph-askar-07x-reducer.html',
    'fra':'https://www.sharpstar-optics.com/Products_1/34.html',
    'proreview':'https://astrobackyard.com/seestar-s50-pro-review/',
    'photo':'https://astrobackyard.com/wp-content/uploads/2023/12/seestar-s50-smart-telescope.jpg',
    's50manual':'https://i.seestar.com/owe__prod/static/manuals/SeestarManualEN.pdf',
    'review':'https://astrobackyard.com/seestar-s50-review/',
    'history':'https://www.zwoastro.com/2026/12/08/zwo-at-15-from-a-homemade-camera-to-a-global-community/',
    'zwo':'https://www.zwoastro.com/2026/08/25/seestar-s50-pro-now-available-50mm-aperture-revealing-more-of-the-universe/',
    'manual':'https://i.zwoastro.com/wp-content/uploads/2024/12/dbef2476054318a93b1d44caf88827ee.pdf',
    'forum':'https://bbs.zwoastro.com/d/21295-s30-when-will-they-become-available',
    'news':'https://www.seestar.com/blogs/news',
}


def events(root):
    p = root/'events.jsonl'
    return list(map(json.loads,p.read_text(encoding='utf8').splitlines())) if p.exists() else []


def fetch(root, name):
    target = TARGETS[name]
    host = urlsplit(target).netloc
    robots = 'https://'+host+'/robots.txt'
    blobs = BlobStore(root/'objects')
    opener = request.build_opener(NoRedirect())
    history = events(root)
    if any(r['host']==host and r['stop'] for r in history):
        raise ValueError('site stopped')
    if any(r['url']==target for r in history):
        raise ValueError('already attempted')
    if name in ('photo','proreview'):
        links = root/'leads.jsonl'
        if not links.exists() or not any(x['target']==target and x['status']=='仅线索'
                for x in map(json.loads,links.read_text(encoding='utf8').splitlines())):
            raise ValueError('missing parent')
    for url in (robots,target):
        delay = 6
        if url == target:
            ok, delay = robots_rule(policy,target)
            if not ok or delay>60:
                raise ValueError('policy_denied')
        if history:
            elapsed = time.time()-datetime.fromisoformat(history[-1]['utc']).timestamp()
            time.sleep(max(0,max(6,delay)-elapsed))
        row, data = _result(url,opener,[],allowed_urls={url},body_limit=131072 if url==robots else 10000000,agent=AGENT)
        valid = bool(data and row.get('status')==200)
        if valid and url==robots:
            valid = row['content_type']=='text/plain' and b'user-agent:' in data.lower()
            policy = data
        elif valid and url.endswith('.pdf'):
            valid = data.startswith(b'%PDF-') and row['content_type']=='application/pdf'
        elif valid and url.endswith('.jpg'):
            valid = data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9') and row['content_type']=='image/jpeg'
        elif valid:
            valid = row['content_type']=='text/html' and not re.search(
                rb'(?i)<title[^>]*>[^<]*(captcha|sign in|log in|just a moment|access denied)|cf-chl-|verify you are human',data)
        row.update(utc=datetime.now(timezone.utc).isoformat(),host=host,stop=not valid,
                   final=url if data else None,blob=blobs.put(data) if valid else None)
        with (root/'events.jsonl').open('a',encoding='utf8') as f:
            print(json.dumps(row),file=f)
        history.append(row)
        print(row.get('status'),row['outcome'],row.get('bytes'),row.get('error',''),row['stop'])
        if not valid:
            return False
    return True


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('name',choices=TARGETS)
    p.add_argument('--live',required=True,action='store_true')
    args=p.parse_args()
    args.root.mkdir(parents=True,exist_ok=True)
    lock=args.root/'active.lock'
    lock.touch(exist_ok=False)
    try:
        if not fetch(args.root,args.name):
            raise SystemExit(2)
    finally:
        lock.unlink()





