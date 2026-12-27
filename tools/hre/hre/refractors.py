"""Refractor evidence index and append-only human/agent checks."""
import argparse
import json
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from bs4 import BeautifulSoup
from .archive import BlobStore
from .industry_fetch import events, TARGETS
from .research import key

SITES = {TARGETS[k]:k for k in ('fra','urban','cosmos')}
MODEL = re.compile(r'\bFRA\s?400\b(?![- ](?:C|Pro)\b)',re.I)
STATES = {'待审核','待补证','已复核','冲突','公开候审'}
PARSER = 'fra/1'


def norm(t):
    return ' '.join(t.split())


def parse(url, raw):
    site = SITES[url]
    text = raw.decode('utf8')
    soup = BeautifulSoup(text,'html.parser')
    canonical = soup.select_one('link[rel=canonical]')
    if not canonical or canonical.get('href') != url:
        raise ValueError('canonical mismatch')
    starts = [0]+[m.end() for m in re.finditer('\n',text)]

    def ref(tag):
        pos = starts[tag.sourceline-1]+tag.sourcepos
        end = text.index('</'+tag.name+'>',pos)+len(tag.name)+3
        return dict(start=len(text[:pos].encode()),end=len(text[:end].encode()),
                    value=norm(tag.get_text(' ',strip=True)))

    def attr(sel,field='content'):
        tag = soup.select_one(sel)
        return tag.get(field) if tag else None

    def label(sel):
        tag = soup.select_one(sel)
        return norm(tag.get_text()) if tag else None

    published = attr('meta[property="article:published_time"]') or attr('time','datetime')
    updated = attr('meta[property="article:modified_time"]')
    selector = '.entry-content p' if site=='urban' else 'p'
    tags = soup.select(selector)
    body = [norm(x.get_text(' ',strip=True)) for x in tags]
    title = label('h1') or label('title')
    author = attr('meta[name=author]') or label('[rel=author],.blog-author-name')
    doc = dict(source=key(url),url=url,origin=site,parser=PARSER,author=author,
               title=title,published=published,updated=updated,
               rights='内部核对，公开权限未核',model='Askar FRA400',
               version=key(url,title,published,updated,author,*body))
    hits = []
    for i,t in enumerate(body):
        if site=='fra' and 'first-come' in t and i+1<len(body) and MODEL.search(body[i+1]):
            hits.append(('规格',i,[i,i+1]))
        elif site=='cosmos' and 'Order placed!' in t and MODEL.search(t):
            hits.append(('规格',i,[i]))
            hits.append(('作者自述下单',i,[0,i,i+1]))
        elif site=='urban' and 'using the Askar' in t and MODEL.search(t):
            hits.append(('作者自述使用',i,[0,i]))
    for action,i,indices in hits:
        quote = body[i]
        if action=='规格':
            match = re.search(r'(\d+)mm.{0,35}focal length of (\d+)mm',quote)
            if not match:
                continue
        value = list(map(int,match.groups())) if action=='规格' else None
        event = key(doc['model'],action, None if value else doc['source'])
        group = key(event,value)
        if max(indices)>=len(tags):
            continue
        yield dict(**doc,event=event,group=group,action=action,mm=value,selector=selector,
                   assertion=key(doc['version'],PARSER,event,quote),same_text=key(quote.casefold()),
                   quote=quote,paragraph=i,refs=[ref(tags[n]) for n in indices],
                   context_date=body[0] if site!='fra' else None,
                   event_date=None,independence='未核')


def connect(root):
    db=sqlite3.connect(root/'audit.sqlite')
    db.executescript("""
    PRAGMA foreign_keys=ON;
    CREATE TABLE IF NOT EXISTS evidence(id TEXT PRIMARY KEY, data TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS links(id TEXT REFERENCES evidence, sha TEXT, pos INTEGER, refs TEXT,
      PRIMARY KEY(id,sha,pos));
    CREATE TABLE IF NOT EXISTS checks(id TEXT REFERENCES evidence, rev INTEGER, state TEXT,
      actor TEXT, note TEXT, utc TEXT, counter TEXT, PRIMARY KEY(id,rev));
    CREATE TRIGGER IF NOT EXISTS immutable BEFORE UPDATE ON checks BEGIN SELECT RAISE(ABORT,'append only'); END;
    CREATE TRIGGER IF NOT EXISTS preserve BEFORE DELETE ON checks BEGIN SELECT RAISE(ABORT,'append only'); END;
    """)
    return db


def build(root,db):
    blobs=BlobStore(root/'objects')
    with db:
        for r in events(root):
            if not r.get('blob') or r['url'] not in SITES:
                continue
            raw=blobs.get(r['blob'])
            for x in parse(r['url'],raw):
                refs=x.pop('refs')
                pos=x.pop('paragraph')
                ident=x['assertion']
                db.execute('INSERT OR IGNORE INTO evidence VALUES(?,?)',(ident,json.dumps(x)))
                db.execute('INSERT OR IGNORE INTO links VALUES(?,?,?,?)',
                           (ident,r['blob'],pos,json.dumps(refs)))


def check(db,ident,rev,state,actor,note,counter=None,utc=None):
    if state not in STATES or not actor.strip() or not note.strip():
        raise ValueError('invalid check')
    with db:
        db.execute('BEGIN IMMEDIATE')
        old=db.execute('SELECT rev,state FROM checks WHERE id=? ORDER BY rev DESC LIMIT 1',
                       (ident,)).fetchone() or (0,'待审核')
        if old[0]!=rev:
            raise ValueError('stale revision')
        if state=='公开候审' and old[1]!='已复核':
            raise ValueError('review required')
        if state=='冲突' and not (counter and counter.strip()):
            raise ValueError('counter reference required')
        if not db.execute('SELECT 1 FROM evidence WHERE id=?',(ident,)).fetchone():
            raise ValueError('unknown assertion')
        db.execute('INSERT INTO checks VALUES(?,?,?,?,?,?,?)',
                   (ident,rev+1,state,actor,note,utc or datetime.now(timezone.utc).isoformat(),counter))


def report(root,db):
    blobs=BlobStore(root/'objects')
    rows=[]
    for ident,data in db.execute('SELECT * FROM evidence ORDER BY id'):
        x=json.loads(data)
        x['locations']=[]
        for sha,pos,refs in db.execute('SELECT sha,pos,refs FROM links WHERE id=? ORDER BY sha,pos',(ident,)):
            raw=blobs.get(sha)
            loc=json.loads(refs)
            if loc and 'page' in loc[0]:
                from .fragments import fragments
                pages={r['page']:norm(r['text']) for r in fragments(raw,'pdf')}
            for ref in loc:
                if 'page' in ref:
                    if pages[ref['page']][ref['start']:ref['end']]!=ref['value']:
                        raise ValueError('pdf locator mismatch')
                    continue
                chunk=raw[ref['start']:ref['end']].decode()
                if norm(BeautifulSoup(chunk,'html.parser').get_text(' ',strip=True))!=ref['value']:
                    raise ValueError('locator mismatch')
            if not any(t['value']==x['quote'] for t in loc):
                raise ValueError('quote mismatch')
            x['locations'].append(dict(sha=sha,paragraph=pos,refs=loc))
        x['history']=[dict(zip(('revision','state','actor','note','utc','counter'),r))
                      for r in db.execute('SELECT rev,state,actor,note,utc,counter FROM checks WHERE id=? ORDER BY rev',(ident,))]
        x['state']=x['history'][-1]['state'] if x['history'] else '待审核'
        rows.append(x)
    for x in rows:
        x['related']=[y['assertion'] for y in rows if y['assertion']!=x['assertion'] and x['group']==y['group']]
        x['same_passage']=[y['assertion'] for y in rows if y['assertion']!=x['assertion'] and x['same_text']==y['same_text']]
        x['other_versions']=[y['assertion'] for y in rows if y['source']==x['source'] and y['event']==x['event'] and y['version']!=x['version']]
        x['disagree']=[y['assertion'] for y in rows if y['event']==x['event'] and y['group']!=x['group']]
    (root/'review.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8')
    return rows


def snapshot(root,pool,db):
    from .snapshot import backup
    log=backup(root,pool)
    rows=db.execute('SELECT * FROM checks ORDER BY id,rev').fetchall()
    return BlobStore(pool/'objects').put(json.dumps(dict(schema='fra1',log=log,checks=rows)).encode())


def recover(root,pool,token):
    src=BlobStore(pool/'objects')
    meta=json.loads(src.get(token))
    if meta['schema']!='fra1':
        raise ValueError('schema')
    log=src.get(meta['log'])
    root.mkdir(exist_ok=False)
    dst=BlobStore(root/'objects')
    for r in map(json.loads,log.splitlines()):
        if r.get('blob'):
            dst.put(src.get(r['blob']))
    (root/'events.jsonl').write_bytes(log)
    db=connect(root)
    try:
        build(root,db)
        for ident,rev,state,actor,note,utc,counter in meta['checks']:
            check(db,ident,rev-1,state,actor,note,counter,utc)
        report(root,db)
    finally:
        db.close()


def main():
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    sub=p.add_subparsers(dest='cmd',required=True)
    for k in ('build','list','backup','restore','check'):
        a=sub.add_parser(k)
        if k in ('backup','restore'):
            a.add_argument('pool',type=Path)
        if k=='restore':
            a.add_argument('snapshot')
        if k=='check':
            a.add_argument('id')
            a.add_argument('revision',type=int)
            a.add_argument('state',choices=sorted(STATES))
            a.add_argument('actor')
            a.add_argument('note')
            a.add_argument('--counter')
    a=p.parse_args()
    if a.cmd=='restore':
        recover(a.root,a.pool,a.snapshot)
        return
    db=connect(a.root)
    try:
        if a.cmd=='build':
            build(a.root,db)
        if a.cmd=='check':
            check(db,a.id,a.revision,a.state,a.actor,a.note,a.counter)
        if a.cmd=='backup':
            print(snapshot(a.root,a.pool,db))
            return
        for x in report(a.root,db):
            print(x['assertion'][:10],x['origin'],x['action'],x['mm'],x['published'],
                  len(x['locations']),x['state'],len(x['history']))
    finally:
        db.close()


if __name__=='__main__':
    main()

