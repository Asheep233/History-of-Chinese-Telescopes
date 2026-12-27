"""Normalized source fragments. No remote access, no attachment execution."""
from io import BytesIO
from datetime import datetime
from hashlib import sha256
import re
from urllib.parse import urljoin,urlsplit
from bs4 import BeautifulSoup


def fragments(data,kind,base='',parent=None):
    if len(data)>12_000_000:
        raise ValueError('input too large')
    common=dict(sha=sha256(data).hexdigest(),kind=kind,parent=parent,source=base,
                parser='fragment/1',date_raw=None,precision='unknown',attachments=[])
    if kind=='pdf':
        from pypdf import PdfReader
        doc=PdfReader(BytesIO(data),strict=True)
        if doc.is_encrypted or len(doc.pages)>100:
            raise ValueError('unsupported pdf')
        for i,page in enumerate(doc.pages,1):
            text=page.extract_text()
            yield dict(common,locator=f'page:{i}',page=i,text=text,needs_ocr=not text.strip())
    elif kind=='forum':
        soup=BeautifulSoup(data.decode('utf8'),'html.parser')
        for post in soup.select('article[data-post-id]'):
            pid=post['data-post-id']
            body=post.select_one('.post-body')
            if not body or not pid:
                continue
            when=post.select_one('time[datetime]')
            raw=when.get('datetime') if when else None
            precision='unknown'
            if raw:
                try:
                    datetime.fromisoformat(raw)
                    precision='day' if len(raw)==10 else 'timestamp'
                except ValueError:
                    pass
            quoted=[q.get_text(' ',strip=True) for q in body.select('blockquote')]
            for q in body.select('blockquote,.signature'):
                q.decompose()
            attachments=[]
            for a in body.select('a[download],a.attachment'):
                if not a.get('href'):
                    continue
                url=urljoin(base,a['href'])
                if urlsplit(url).scheme=='https':
                    attachments.append(dict(url=url,label=a.get_text(strip=True),post=pid,
                                             status='not_fetched'))
            yield dict(common,locator='post:'+pid,post_key=pid,floor=post.get('data-floor'),
                       role=post.get('data-role'),date_raw=raw,precision=precision,
                       text=body.get_text(' ',strip=True),quoted=quoted,attachments=attachments)
    elif kind=='attachment':
        mime='application/pdf' if data.startswith(b'%PDF-') else (
            'image/jpeg' if data.startswith(b'\xff\xd8\xff') else 'application/octet-stream')
        yield dict(common,locator='blob:'+common['sha'],mime=mime,size=len(data),text='')
    else:
        raise ValueError('unsupported kind')


def main():
    import argparse
    import json
    from pathlib import Path
    from .archive import BlobStore
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('kind',choices=('forum','pdf','attachment'))
    p.add_argument('file',type=Path)
    p.add_argument('--base',default='')
    p.add_argument('--parent')
    a=p.parse_args()
    with a.file.open('rb') as f:
        raw=f.read(12000001)
    parts=list(fragments(raw,a.kind,a.base,a.parent))
    if not parts:
        p.error('no readable fragments')
    sha=BlobStore(a.root/'objects').put(raw)
    directory=a.root/'fragments'
    directory.mkdir(exist_ok=True)
    identity=sha256(json.dumps([sha,a.kind,a.base,a.parent]).encode()).hexdigest()
    output=directory/(identity+'.jsonl')
    output.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in parts),encoding='utf8')
    print(sha,len(parts),output)


if __name__=='__main__':
    main()

