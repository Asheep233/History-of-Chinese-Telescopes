"""Unified, content-addressed fragment index. No upload or publication."""
from pathlib import Path
import json
import re
from .archive import BlobStore
from .fragments import fragments
from .research import key
from .sources import PDF_URL

VERIFIED='010cec50cc2d2d7292c6000dd8eeb9b1229c7770a1287cd7b54ef7f59fc3c48e'


def ingest(root,db,raw,kind,source,parent=None):
    sha=BlobStore(root/'objects').put(raw)
    rows=list(fragments(raw,kind,source,parent))
    if not rows:
        raise ValueError('no fragments')
    if kind=='pdf':
        rows.extend(fragments(raw,'attachment',source,parent))
    for r in rows:
        ident=key(sha,source,parent,r['kind'],r['locator'])
        db.execute('INSERT OR IGNORE INTO pieces VALUES(?,?,?)',(ident,sha,json.dumps(r)))
    if source==PDF_URL and sha==VERIFIED and kind=='pdf':
        review_pdf(db,rows[0])
    return sha


def review_pdf(db,r):
    text=' '.join(r['text'].split())
    phrases=['July 2018','Sky-Watcher Evostar 72ED DS-Pro','Aperture 72mm • Focal length 420mm']
    refs=[]
    for part in phrases:
        start=text.index(part)
        refs.append(dict(page=1,printed='94–95',start=start,end=start+len(part),value=part))
    version=key(PDF_URL,r['sha'])
    for action,quote,mm in [('刊期与型号',phrases[1],None),('规格',phrases[2],[72,420])]:
        event=key('Sky-Watcher Evostar 72ED DS-Pro',action)
        ident=key(version,event,quote)
        x=dict(assertion=ident,source=key(PDF_URL),url=PDF_URL,origin='BBC Sky at Night Magazine',
               author='Paul Money',parser='review-pdf/1',version=version,event=event,group=key(event,mm),
               model='Sky-Watcher Evostar 72ED DS-Pro',action=action,mm=mm,quote=quote,
               published='2018-07',precision='month',published_basis='印刷刊期',
               pdf_creation="D:20180824091711+01'00'",capture_date=None,event_date=None,
               same_text=key(quote),rights='版权资料，内部复核',independence='经销网站转载同一杂志文章，仅计一源')
        db.execute('INSERT OR IGNORE INTO evidence VALUES(?,?)',(ident,json.dumps(x)))
        db.execute('INSERT OR IGNORE INTO links VALUES(?,?,?,?)',(ident,r['sha'],1,json.dumps(refs)))


def index_pieces(root,db):
    db.execute('CREATE VIRTUAL TABLE IF NOT EXISTS piece_index USING fts5(id UNINDEXED,body)')
    db.execute('DELETE FROM piece_index')
    blobs=BlobStore(root/'objects')
    checked=set()
    for ident,sha,data in db.execute('SELECT id,sha,data FROM pieces'):
        if sha not in checked:
            blobs.get(sha)
            checked.add(sha)
        row=json.loads(data)
        if row['sha']!=sha:
            raise ValueError('fragment hash mismatch')
        db.execute('INSERT INTO piece_index VALUES(?,?)',(ident,row['text']))


def packet(root,db,rows):
    folder=root/'flow-review'
    with (folder/'agent.jsonl').open('w',encoding='utf8') as f:
        for x in rows:
            history=x['history']
            task=dict(assertion=x['assertion'],version=x['version'],state=x['state'],
                      revision=len(history),source=x['url'],locations=x['locations'],
                      checks=['原件与定位','型号及代际','刊期、快照与交付','独立性及转载','反证','权利边界'],
                      instruction='逐项回查原件，记录依据和缺失。不得推断交付或批准公开。')
            print(json.dumps(task,ensure_ascii=False),file=f)
    with (folder/'pieces.jsonl').open('w',encoding='utf8') as f:
        for ident,data in db.execute('SELECT id,data FROM pieces ORDER BY id'):
            row=json.loads(data)
            row.pop('text',None)
            row.pop('quoted',None)
            print(json.dumps(dict(id=ident,**row),ensure_ascii=False),file=f)


def public_queue(root,rows):
    # Explicit local staging only. Never include private quotes, hashes, identities or notes.
    from .sources import allowed
    folder=root/'public-candidates'
    folder.mkdir(exist_ok=True)
    approved=[dict(url=x['url'],id=x['assertion']) for x in rows
              if x['state']=='公开候审' and allowed(x['url'])]
    (folder/'links.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in approved),encoding='utf8')
    return len(approved)

