"""Single-writer, offline-first Sharpstar catalog workflow."""
import argparse
import json
import re
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib import request
from urllib.parse import urljoin,urlsplit
from .sources import PDF_URL,allowed as permitted,normalize,REGISTRY,crosslinks,search_rows,ALIASES
from bs4 import BeautifulSoup
from .archive import BlobStore
from .astronomy_probe import AGENT, robots_rule
from .http_probe import NoRedirect, _result
from .industry_fetch import TARGETS,events
from .refractors import connect,report,check,build,key,norm

SEED=TARGETS['fra']
HOST='www.sharpstar-optics.com'
ROBOTS='https://'+HOST+'/robots.txt'
SAFE=re.compile(r'https://www\.sharpstar-optics\.com/Products_1/[A-Za-z0-9_-]{1,48}\.html')
TOPIC=re.compile(r'(?:ASKAR\s+)?(FRA(?:300PRO|400C?|500|600)|107PHQ|72ED)',re.I)
TABLES=('evidence','links','checks','jobs','edges','hosts','requests','topics','pieces')


def topic(value):
    m=TOPIC.fullmatch(normalize(value))
    if not m:
        raise argparse.ArgumentTypeError('expected Askar FRA300pro, FRA400, FRA400C, FRA500, FRA600 or 107PHQ')
    return m[1].upper()


def init(root):
    db=connect(root)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS pieces(id TEXT PRIMARY KEY,sha TEXT,data TEXT);
    CREATE TABLE IF NOT EXISTS topics(model TEXT PRIMARY KEY);
    CREATE TABLE IF NOT EXISTS jobs(url TEXT PRIMARY KEY, model TEXT, origin TEXT, status TEXT,
       attempts INTEGER DEFAULT 0, due REAL DEFAULT 0, sha TEXT, error TEXT);
    CREATE TABLE IF NOT EXISTS edges(parent TEXT, sha TEXT, anchor INTEGER, label TEXT, child TEXT,
       PRIMARY KEY(parent,sha,anchor));
    CREATE TABLE IF NOT EXISTS hosts(host TEXT PRIMARY KEY, next REAL, blocked TEXT);
    CREATE TABLE IF NOT EXISTS requests(n INTEGER PRIMARY KEY,data TEXT);
    """)
    with db:
        db.executemany('INSERT OR IGNORE INTO hosts VALUES(?,0,NULL)',[(h,) for h in REGISTRY])
        # An interruption during actual I/O has unknown outcome. Never resend blindly.
        for u, in db.execute("SELECT url FROM jobs WHERE status='sending'").fetchall():
            stop(db,'interrupted_request',urlsplit(u).netloc)
    return db


def stop(db,reason,host=HOST):
    db.execute('UPDATE hosts SET blocked=? WHERE host=?',(reason,host))
    db.execute("UPDATE jobs SET status='blocked',error=? WHERE status IN ('pending','sending','retry') AND url LIKE ?",(reason,'https://'+host+'/%'))


def enqueue(db,url,model,origin):
    if not permitted(url):
        return
    blocked=db.execute('SELECT blocked FROM hosts WHERE host=?',(urlsplit(url).netloc,)).fetchone()[0]
    db.execute("INSERT OR IGNORE INTO jobs(url,model,origin,status,error) VALUES(?,?,?,?,?)",
               (url,model,origin,'blocked' if blocked else 'pending',blocked))


def discover(db,url,sha,raw,model):
    soup=BeautifulSoup(raw.decode('utf8'),'html.parser')
    for i,a in enumerate(soup.select('a[href]')):
        label=norm(a.get_text(' ',strip=True))
        if label.upper()!=model:
            continue
        child=urljoin(url,a['href'])
        if SAFE.fullmatch(child) and child!=url:
            db.execute('INSERT OR IGNORE INTO edges VALUES(?,?,?,?,?)',(url,sha,i,label,child))
            enqueue(db,child,model,'discovered')


def plan(root,db,model):
    blobs=BlobStore(root/'objects')
    with db:
        db.execute('INSERT OR IGNORE INTO topics VALUES(?)',(model,))
        enqueue(db,SEED,'FRA400','seed')
        for row in events(root):
            if row.get('host')==HOST and row.get('stop'):
                stop(db,'prior_stop')
            if row['url']==SEED and row.get('blob'):
                db.execute("UPDATE jobs SET status='stored',sha=? WHERE url=? AND sha IS NULL",
                           (row['blob'],SEED))
        for url,sha in db.execute("SELECT url,sha FROM jobs WHERE status='done' AND sha IS NOT NULL").fetchall():
            discover(db,url,sha,blobs.get(sha),model)


def discover_external(db,parent,sha,raw,model):
    for i,label,child in crosslinks(parent,raw,model):
        db.execute('INSERT OR IGNORE INTO edges VALUES(?,?,?,?,?)',(parent,sha,i,label,child))
        enqueue(db,child,model,'cross_link')


def external(root,db,model):
    if model!='FRA400':
        raise ValueError('no registered review seed for this model')
    parent=TARGETS['urban']
    with db:
        db.execute('INSERT OR IGNORE INTO topics VALUES(?)',(model,))
        enqueue(db,parent,model,'review_seed')
        for r in events(root):
            if r.get('stop') and r.get('host') in REGISTRY:
                stop(db,'prior_stop',r['host'])
            if r['url']==parent and r.get('blob'):
                db.execute("UPDATE jobs SET status='stored',sha=? WHERE url=? AND sha IS NULL",(r['blob'],parent))


def dealer(url,model,raw):
    text=raw.decode('utf8')
    soup=BeautifulSoup(text,'html.parser')
    canonical=soup.select_one('link[rel=canonical]')
    if canonical and canonical.get('href')!=url:
        return
    tags=soup.select('h1')
    for i,h in enumerate(tags):
        title=norm(h.get_text(' ',strip=True))
        if not re.search(r'\bFRA[ -]?400\b',title,re.I) or 'askar' not in title.lower():
            continue
        pos=([0]+[m.end() for m in re.finditer('\n',text)])[h.sourceline-1]+h.sourcepos
        end=text.index('</h1>',pos)+5
        v=key(url,title,*[norm(t.get_text()) for t in soup.select('main p')])
        event=key(url,model,'经销目录收录')
        yield dict(url=url,source=key(url),version=v,model='Askar '+model,origin=urlsplit(url).netloc,
            parser='dealer/1',event=event,group=key(event),assertion=key(v,event,title),quote=title,
            paragraph=i,selector='h1',same_text=key(title.casefold()),action='经销目录收录',published=None,
            event_date=None,rights='内部核对',independence='商品说明可能同源，待核',
            refs=[dict(start=len(text[:pos].encode()),end=len(text[:end].encode()),value=title)])

        # Compare two labelled rows within one table, never an accessory paragraph.
        starts=[0]+[m.end() for m in re.finditer('\n',text)]
        for table in soup.select('table'):
            fields={}
            for tr in table.select('tr'):
                th,td=tr.select_one('th'),tr.select_one('td')
                if not th or not td:
                    continue
                label=norm(th.get_text()).casefold()
                number=re.match(r'^(\d+)\s*mm\b',norm(td.get_text()),re.I)
                if label not in ('telescope aperture','focal length (mm)') or not number:
                    continue
                j=starts[tr.sourceline-1]+tr.sourcepos
                k=text.index('</tr>',j)+5
                fields.setdefault(label,[]).append((int(number[1]),dict(start=len(text[:j].encode()),
                    end=len(text[:k].encode()),value=norm(tr.get_text(' ',strip=True)))))
            if len(fields)!=2 or any(len(x)!=1 for x in fields.values()):
                continue
            values,refs=zip(*(fields[k][0] for k in ('telescope aperture','focal length (mm)')))
            event=key('Askar '+model,'规格',None)
            version=key(v,values)
            yield dict(url=url,source=key(url),version=version,model='Askar '+model,origin=urlsplit(url).netloc,
                parser='dealer/2',event=event,group=key(event,values),assertion=key(version,event,values),
                quote=title,paragraph=i,selector='h1 + table tr',same_text=key(title,values),
                action='规格',mm=list(values),published=None,event_date=None,rights='内部核对',
                independence='经销参数可能来自厂商，未独立测量',
                refs=[dict(start=len(text[:pos].encode()),end=len(text[:end].encode()),value=title),*refs])


def send(root,db,url,target,delay,opener):
    host=urlsplit(target).netloc
    robots='https://'+host+'/robots.txt'
    if url not in (robots,target) or not permitted(target):
        raise ValueError('policy_denied')
    due,blocked=db.execute('SELECT next,blocked FROM hosts WHERE host=?',(host,)).fetchone()
    if blocked:
        raise ValueError('blocked')
    time.sleep(max(0,due-time.time()))
    with db:
        db.execute("UPDATE jobs SET status='sending',attempts=attempts+? WHERE url=?",(int(url==robots),target))
    row,raw=_result(url,opener,[],allowed_urls={url},body_limit=131072 if url==robots else (12000000 if url==PDF_URL else 4000000),agent=AGENT)
    row.update(url=url,host=host,utc=datetime.now(timezone.utc).isoformat(),target=target,final=url if raw else None)
    ok=raw and row.get('status')==200
    reason=None
    if not ok:
        reason=row['outcome'] if row.get('outcome') in ('network_error','body_too_large') else 'http_'+str(row.get('status'))
    elif url==robots:
        try:
            allowed,interval=robots_rule(raw,target)
            if not allowed or interval>60 or row['content_type']!='text/plain':
                reason='policy_denied'
            delay=max(delay,interval)
        except (ValueError,UnicodeError,OverflowError):
            reason='invalid_policy'
    elif url==PDF_URL:
        if row['content_type']!='application/pdf' or not raw.startswith(b'%PDF-'):
            reason='invalid_pdf'
    elif row['content_type']!='text/html' or re.search(
            rb'(?is)<title[^>]*>[^<]*(captcha|sign in|log in|just a moment|access denied)|cf-chl-|verify you are human|type=["\x27]password|g-recaptcha',raw):
        reason='restricted_content'
    row['blob']=BlobStore(root/'objects').put(raw) if ok and not reason else None
    row['stop']=bool(reason and reason!='network_error')
    row['reason']=reason
    with db:
        db.execute('INSERT INTO requests(data) VALUES(?)',(json.dumps(row),))
        db.execute('UPDATE hosts SET next=? WHERE host=?',(time.time()+max(8,delay),host))
        if reason=='network_error':
            db.execute("""UPDATE jobs SET status=CASE WHEN attempts>=2 THEN 'failed' ELSE 'retry' END,
                       due=?,error=? WHERE url=?""",(time.time()+120,reason,target))
        elif reason:
            stop(db,reason,host)
        elif url==robots:
            db.execute("UPDATE jobs SET status='pending' WHERE url=?",(target,))
        else:
            db.execute("UPDATE jobs SET status='stored',sha=?,error=NULL WHERE url=?",(row['blob'],target))
    return None if reason else delay


def process(root,db):
    for url,model,sha in db.execute("SELECT url,model,sha FROM jobs WHERE status='stored'").fetchall():
        raw=BlobStore(root/'objects').get(sha)
        if url==PDF_URL:
            from .vault import ingest
            try:
                with db:
                    ingest(root,db,raw,'pdf',url)
                    db.execute("UPDATE jobs SET status='done' WHERE url=?",(url,))
            except Exception as exc:
                with db:
                    db.execute("UPDATE jobs SET status='unparsed',error=? WHERE url=?",(type(exc).__name__,url))
            continue
        with db:
            for (wanted,) in db.execute('SELECT model FROM topics').fetchall():
                discover(db,url,sha,raw,wanted)
            if url==TARGETS['urban']:
                discover_external(db,url,sha,raw,model)
            if url in (SEED,TARGETS['urban']):
                from .refractors import parse
                entries=list(parse(url,raw))
            elif urlsplit(url).netloc!=HOST:
                entries=list(dealer(url,model,raw))
            else:
                entries=list(catalog(url,model,raw))
            for x in entries:
                refs=x.pop('refs')
                pos=x.pop('paragraph')
                db.execute('INSERT OR IGNORE INTO evidence VALUES(?,?)',(x['assertion'],json.dumps(x)))
                db.execute('INSERT OR IGNORE INTO links VALUES(?,?,?,?)',(x['assertion'],sha,pos,json.dumps(refs)))
            db.execute("UPDATE jobs SET status=? WHERE url=?",('done' if entries else 'unparsed',url))


def run(root,db,limit,opener=None):
    process(root,db)
    opener=opener or request.build_opener(NoRedirect())
    for _ in range(limit):
        job=db.execute("""SELECT url FROM jobs WHERE status IN ('pending','retry') AND due<=?
                          ORDER BY rowid LIMIT 1""",(time.time(),)).fetchone()
        if not job:
            break
        url=job[0]
        if not permitted(url):
            with db:
                stop(db,'invalid_url')
            break
        delay=send(root,db,'https://'+urlsplit(url).netloc+'/robots.txt',url,8,opener)
        if delay is None or send(root,db,url,url,delay,opener) is None:
            break
        process(root,db)


def catalog(url,model,raw):
    text=raw.decode('utf8')
    soup=BeautifulSoup(text,'html.parser')
    if not soup.select_one('link[rel=canonical]') or soup.select_one('link[rel=canonical]').get('href')!=url:
        return
    tags=soup.select('p')
    ps=[norm(p.get_text(' ',strip=True)) for p in tags]
    starts=[0]+[m.end() for m in re.finditer('\n',text)]
    version=key(url,*ps)
    def location(i):
        pos=starts[tags[i].sourceline-1]+tags[i].sourcepos
        end=text.index('</p>',pos)+4
        return dict(start=len(text[:pos].encode()),end=len(text[:end].encode()),value=ps[i])
    pattern=r'\b'+re.escape(model)+r'\b'
    for i,p in enumerate(ps):
        if p.lower() not in ('aperture','aperture size') or i+3>=len(ps) or ps[i+2].lower()!='focal length':
            continue
        labels=[n for n in range(max(0,i-12),i) if re.search(pattern,ps[n],re.I) and '|' not in ps[n]]
        dims=[re.fullmatch(r'(\d+)\s*mm',ps[n],re.I) for n in (i+1,i+3)]
        if not labels or not all(dims):
            continue
        mm=[int(m[1]) for m in dims]
        event=key('Askar '+model,'规格',None)
        yield dict(url=url,source=key(url),version=version,model='Askar '+model,origin=HOST,
                   parser='catalog/2',event=event,group=key(event,mm),assertion=key(version,event,mm),
                   quote=p,paragraph=i,same_text=key(model,mm),action='规格',mm=mm,published=None,
                   event_date=None,rights='仅内部核对',independence='未核',
                   refs=[location(n) for n in [labels[-1],i,i+1,i+2,i+3]])
    for i,p in enumerate(ps):
        if '|' in p or '｜' in p or not re.search(r'optical|quintuplet|focuser|aperture|tube diameter',p,re.I):
            continue
        if not re.search(r'\b'+re.escape(model)+r'\b',p,re.I) or len(p)<45:
            continue
        pos=starts[tags[i].sourceline-1]+tags[i].sourcepos
        end=text.index('</p>',pos)+4
        event=key('Askar',model,'目录描述')
        yield dict(url=url,source=key(url),version=version,model='Askar '+model,origin=HOST,
                   parser='catalog/2',event=event,group=key(event),assertion=key(version,event,p,"catalog/2"),
                   quote=p,paragraph=i,same_text=key(p.casefold()),action='目录描述',published=None,
                   event_date=None,rights='仅内部核对',independence='未核',
                   refs=[dict(start=len(text[:pos].encode()),end=len(text[:end].encode()),value=p)])


def refresh(db,model):
    with db:
        for url, in db.execute("SELECT url FROM jobs WHERE status='done' AND model=?",(model,)).fetchall():
            if db.execute('SELECT blocked FROM hosts WHERE host=?',(urlsplit(url).netloc,)).fetchone()[0]:
                continue
            last=next((json.loads(j)['utc'] for j, in db.execute('SELECT data FROM requests ORDER BY n DESC')
                       if json.loads(j)['url']==url),None)
            if last and time.time()-datetime.fromisoformat(last).timestamp()>=86400:
                db.execute("UPDATE jobs SET status='pending',attempts=0,due=0 WHERE url=?",(url,))


def index(db,rows):
    with db:
        db.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS model_index USING
                    fts5(ident UNINDEXED,origin,model,description,tokenize='unicode61')""")
        db.execute('DELETE FROM model_index')
        for x in rows:
            host=urlsplit(x['url']).netloc
            kind=REGISTRY.get(host,('archive',))[0]
            x['source_type']={'dealer':'经销目录','manufacturer':'厂商目录','review':'个人评测',
                              'archive':'外部器材记录','pdf':'杂志评测转载'}[kind]
            x['same_value_domains']=sorted({urlsplit(y['url']).netloc for y in rows
                 if y['assertion'] in x['related'] and y['source']!=x['source']})
            x['version_notes']=[dict(id=y['assertion'],version=y['version'],mm=y.get('mm'),
                                    changed=y['group']!=x['group']) for y in rows
                                    if y['assertion'] in x['other_versions']]
            db.execute('INSERT INTO model_index VALUES(?,?,?,?)',(x['assertion'],host,
                 ('72ED' if x['parser']=='review-pdf/1' else normalize(x['model']))+' '+' '.join(ALIASES),x['action']+' '+x['quote']+' '+str(x.get('mm',''))))


def output(root,db):
    import csv
    rows=report(root,db)
    active=[x for x in rows if x['parser']!='catalog/1']
    ids={x['assertion'] for x in active}
    for x in active:
        for field in ('related','same_passage','other_versions','disagree'):
            x[field]=[i for i in x[field] if i in ids]
    from .vault import index_pieces,packet
    with db:
        index_pieces(root,db)
    index(db,active)
    folder=root/'flow-review'
    folder.mkdir(exist_ok=True)
    packet(root,db,active)
    fields=['assertion','model','action','state','url','version','origin','event_date','source_type','independence','mm','related','other_versions','disagree']
    with (folder/'review.tsv').open('w',encoding='utf-8-sig',newline='') as t, \
         (folder/'review.md').open('w',encoding='utf8') as m, \
         (folder/'review.jsonl').open('w',encoding='utf8') as j:
        writer=csv.DictWriter(t,fieldnames=fields,extrasaction='ignore',delimiter='\t')
        writer.writeheader()
        print('# 私有审核清单\n',file=m)
        for x in active:
            writer.writerow(x)
            print(json.dumps(x,ensure_ascii=False),file=j)
            loc=x['locations'][0]
            print(f"## {x['model']} · {x['action']} · {x['state']}\n\n{x['url']}\n\n"
                  f"段落 {loc['paragraph']} · SHA256 {loc['sha']}\n\n"
                  f"{x['source_type']} · {x['independence']} · 同值关联 {len(x['related'])} · 差异 {len(x['disagree'])} · 其他版本 {len(x['other_versions'])}\n\n候选 {x['assertion']}\n\n{x.get('mm') or '时间待核'}\n",file=m)
    (root/'review.jsonl').write_bytes((folder/'review.jsonl').read_bytes())
    with (folder/'requests.jsonl').open('w',encoding='utf8') as f:
        for j, in db.execute('SELECT data FROM requests ORDER BY n'):
            print(j,file=f)
    with (folder/'discovery.jsonl').open('w',encoding='utf8') as f:
        for row in db.execute('SELECT parent,sha,anchor,label,child FROM edges ORDER BY parent,anchor'):
            print(json.dumps(dict(zip(('parent','sha','anchor','label','child'),row))),file=f)
    summary=dict(jobs=db.execute('SELECT model,origin,status,attempts,error FROM jobs ORDER BY rowid').fetchall(),
                 requests=db.execute('SELECT count(*) FROM requests').fetchone()[0],
                 candidates=len(active),edges=db.execute('SELECT count(*) FROM edges').fetchone()[0])
    print(json.dumps(summary,ensure_ascii=False))


def snapshot(root,db,pool):
    source=BlobStore(root/'objects')
    dest=BlobStore(pool/'objects')
    db.execute('BEGIN')
    try:
        tables={t:db.execute('SELECT * FROM '+t+' ORDER BY rowid').fetchall() for t in TABLES}
        prior=events(root)
        hashes={x[1] for x in tables['links']} | {x[6] for x in tables['jobs']}
        hashes.update(x[1] for x in tables['pieces'])
        hashes.update(r.get('blob') for r in prior+[json.loads(j) for _,j in tables['requests']])
        for h in sorted(hashes-{None}):
            dest.put(source.get(h))
        return dest.put(json.dumps(dict(schema='flow8',tables=tables,prior=prior,
                                       hashes=sorted(hashes-{None})),sort_keys=True).encode())
    finally:
        db.rollback()


def restore(root,pool,token):
    src=BlobStore(pool/'objects')
    manifest=json.loads(src.get(token))
    manifest['tables'].setdefault('pieces',[])
    if manifest['schema']!='flow8' or set(manifest['tables'])!=set(TABLES):
        raise ValueError('bad snapshot')
    root.mkdir(exist_ok=False,parents=True)
    dst=BlobStore(root/'objects')
    for h in manifest['hashes']:
        dst.put(src.get(h))
    (root/'events.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in manifest['prior']),encoding='utf8')
    db=init(root)
    try:
        with db:
            db.execute('DELETE FROM hosts')
            for t in TABLES:
                rows=manifest['tables'][t]
                if rows:
                    db.executemany('INSERT INTO '+t+' VALUES('+','.join('?' for _ in rows[0])+')',rows)
        if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok':
            raise ValueError('corrupt database')
        output(root,db)
    finally:
        db.close()


def main():
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('topic',type=topic,nargs='?')
    p.add_argument('--live',action='store_true')
    p.add_argument('--limit',type=int,choices=range(1,4),default=1)
    p.add_argument('--backup',type=Path)
    p.add_argument('--restore',nargs=2,metavar=('POOL','TOKEN'))
    p.add_argument('--reparse',action='store_true')
    p.add_argument('--refresh',action='store_true')
    p.add_argument('--check',nargs=5,metavar=('ID','REV','STATE','ACTOR','NOTE'))
    p.add_argument('--counter')
    p.add_argument('--stage-links',action='store_true')
    p.add_argument('--historic-pdf',action='store_true')
    p.add_argument('--cross',action='store_true')
    p.add_argument('--search',type=topic)
    p.add_argument('--import-file',nargs=2,metavar=('KIND','PATH'))
    p.add_argument('--parent')
    p.add_argument('--find-text')
    a=p.parse_args()
    if a.import_file and a.import_file[0] not in ('attachment','pdf','forum'):
        p.error('invalid fragment kind')
    if a.restore and (a.import_file or a.stage_links or a.historic_pdf or a.find_text):
        p.error('restore must run alone')
    if a.refresh and not a.topic:
        p.error('--refresh requires a topic')
    if a.counter and not a.check:
        p.error('--counter requires --check')
    if a.check and (a.live or a.restore or a.topic or a.reparse):
        p.error('run review separately')
    if a.search and (a.topic or a.restore or a.check or a.live or a.reparse or a.backup):
        p.error('--search must run alone')
    if a.topic=='72ED':
        p.error('use --historic-pdf for 72ED')
    if a.cross and (a.topic!='FRA400' or a.restore):
        p.error('--cross requires FRA400')
    if a.restore:
        if a.topic or a.live or a.backup or a.reparse:
            p.error('restore must run alone')
        restore(a.root,Path(a.restore[0]),a.restore[1])
        return
    if not a.topic and not a.historic_pdf and not a.import_file and not (a.root/'audit.sqlite').is_file():
        p.error('topic required for new project')
    a.root.mkdir(exist_ok=True,parents=True)
    guard=sqlite3.connect(a.root/'worker.sqlite',timeout=0)
    try:
        guard.execute('BEGIN EXCLUSIVE')
        db=init(a.root)
        try:
            if a.find_text:
                q='"'+a.find_text.replace('"','""')+'"'
                print(db.execute("SELECT id,snippet(piece_index,1,'[',']','...',10) FROM piece_index WHERE piece_index MATCH ? LIMIT 12",(q,)).fetchall())
                return
            if a.import_file:
                from .vault import ingest
                kind,path=a.import_file
                with Path(path).open('rb') as f:
                    raw=f.read(12000001)
                with db:
                    ingest(a.root,db,raw,kind,'local:'+Path(path).name,a.parent)
            if a.search:
                matches=search_rows(db,a.search)
                print(json.dumps(dict(model=a.search,count=len(matches),hits=[(i,h,t[:60]) for i,h,t in matches]),ensure_ascii=False))
                return
            if a.historic_pdf:
                with db:
                    enqueue(db,PDF_URL,'72ED','archive_seed')
            if a.topic:
                (external if a.cross else plan)(a.root,db,a.topic)
            if a.check:
                ident,rev,state,actor,note=a.check
                check(db,ident,int(rev),state,actor,note,a.counter)
            if a.refresh:
                refresh(db,a.topic)
            if a.reparse:
                with db:
                    db.execute("UPDATE jobs SET status='stored' WHERE status IN ('done','unparsed')")
            run(a.root,db,a.limit if a.live else 0)
            output(a.root,db)
            if a.stage_links:
                from .vault import public_queue
                print('staged',public_queue(a.root,[json.loads(x) for x in (a.root/'review.jsonl').read_text(encoding='utf8').splitlines()]))
            if a.backup:
                print(snapshot(a.root,db,a.backup))
        finally:
            db.close()
    finally:
        guard.close()


if __name__=='__main__':
    main()

