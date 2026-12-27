"""Offline Seestar source and event index. HTML is untrusted data."""
import argparse
import json
import re
import sqlite3
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urldefrag
from bs4 import BeautifulSoup
from .archive import BlobStore
from .industry_fetch import events, TARGETS
from .research import key

PARSER = 'seestar/1'
MODEL = re.compile(r'\bSeestar\s+(S(?:30|50)(?:\s+(?:Pro|Plus))?)\b', re.I)
RULES = [
    ('厂商回顾','首批发货',re.compile(
        r'In (?P<year>20\d\d), [^.]{1,130}prototype to NEAF\. The first Seestar S50 units began shipping that September\.')),
    ('厂商公告','宣布供应',re.compile(
        r'Seestar today announced the availability of the Seestar S50 Pro Smart Telescope\b')),
    ('作者实测','作者自述拍摄',re.compile(
        r'I took these images using [^.]{1,100} on the Seestar S50 Pro\.')),
    ('作者实测','作者自述拍摄',re.compile(
        r'I took this photo of [^.]{1,90} with the Seestar S50 at [^.]{1,100}\.')),
]


def norm(text):
    return ' '.join(text.split())


def parse(url, raw):
    soup = BeautifulSoup(raw, 'html.parser', from_encoding='utf-8')
    if soup.select_one('link[rel=canonical]')['href'] != url:
        raise ValueError('canonical mismatch')
    review = url in (TARGETS['review'], TARGETS['proreview'])
    if not review and url not in (TARGETS['history'],TARGETS['zwo']):
        raise ValueError('unsupported')
    selector = '.entry-content' if review else '.elementor-widget-theme-post-content'
    containers = soup.select(selector)
    if len(containers)!=1:
        raise ValueError('ambiguous body')
    ps = [norm(p.get_text()) for p in containers[0].select('p')]
    if not any(ps):
        raise ValueError('empty body')
    def meta(name):
        tag = soup.select_one(f'meta[property="article:{name}_time"]')
        return tag['content'] if tag else None
    published, updated = meta('published'), meta('modified')
    author = soup.select_one('.author') if review else None
    title = norm(soup.select_one('h1').get_text())
    source = key(url)
    version = key(source,title,published,updated,*ps)
    visible = next((p.split('.')[0] for p in ps if p.startswith('Last updated:')),None)
    doc = dict(source=source,version=version,url=url,title=title,published=published,
               updated=updated,visible_update=visible,parser=PARSER,selector=selector+' p',
               author=norm(author.get_text()) if author else (None if review else 'ZWO'),
               origin='AstroBackyard' if review else 'ZWO',
               commercial=any('commission' in p.lower() for p in ps),
               permission='仅内部复核，公开权利待核',paragraphs=ps)
    links = []
    for i,a in enumerate(containers[0].select('a[href]')):
        href = a['href']
        try:
            target = urldefrag(urljoin(url,href)).url
            info = urlsplit(target)
            if info.scheme!='https' or not info.hostname or info.username or info.query:
                continue
        except ValueError:
            continue
        label = norm(a.get_text()) or (a.img.get('alt','') if a.img else '')
        suffix = Path(info.path).suffix.lower()
        kind = '附件' if suffix in ('.pdf','.jpg','.png','.jpeg','.webp') else '网页'
        if kind=='网页' and not MODEL.search(label+' '+info.path.replace('-',' ')):
            continue
        links.append(dict(target=target,href=href,kind=kind,label=label,anchor=i,
                          external=info.hostname!=urlsplit(url).hostname))
    return doc,links


def candidates(doc):
    for i,p in enumerate(doc['paragraphs']):
        if doc['origin']=='AstroBackyard' and i and 'Seestar S50 Pro' in doc['paragraphs'][i-1]:
            m = re.fullmatch(r'The preorder price is \$(\d+) USD beginning August (\d{1,2}), (20\d\d)\. Customer orders are scheduled to begin shipping in September\.',p)
            if m and 1<=int(m[2])<=31:
                for action,date,precision in [('预订报价',f'{m[3]}-08-{int(m[2]):02}','日'),
                                               ('计划发货',m[3]+'-09','月（年据上句推定）')]:
                    event = key('ZWO','Seestar','S50 Pro',action)
                    yield dict(assertion=key(doc['version'],event,str(i)),event=event,brand='ZWO',
                        series='Seestar',model='S50 Pro',action=action,role='第三方评测转述',
                        date=date,precision=precision,paragraph=i,offset=0,quote=p,
                        same_text=key(p.casefold()),state='待补证',price_usd=int(m[1]) if action=='预订报价' else None,
                        scope='型号据前段，需核对厂商订单；计划不证明实际发货')
        for role,action,pattern in RULES:
            if (doc['origin']=='AstroBackyard') != (role=='作者实测'):
                continue
            for m in pattern.finditer(p):
                model = MODEL.search(m[0])[1]
                date,precision = None,'未知'
                if action=='首批发货':
                    date,precision = m['year']+'-09','月'
                elif action=='宣布供应' and doc['published']:
                    date,precision = doc['published'][:10],'日（today 按发表日）'
                event = key('ZWO','Seestar',model,action)
                yield dict(assertion=key(doc['version'],event,str(i),str(m.start())),
                           event=event,brand='ZWO',series='Seestar',model=model,action=action,
                           role=role,date=date,precision=precision,paragraph=i,offset=m.start(),
                           quote=m[0],same_text=key(m[0].casefold()),state='待审核',
                           scope={'首批发货':'回顾自述，需同期发货凭据',
                                  '宣布供应':'公告日不能代替首发货日',
                                  '作者自述拍摄':'拍摄日期未知，含佣金披露，不能佐证首发'}[action])


def build(root):
    db = sqlite3.connect(root/'industry.sqlite')
    try:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS documents(version TEXT PRIMARY KEY, data TEXT);
        CREATE TABLE IF NOT EXISTS originals(version TEXT,sha TEXT,PRIMARY KEY(version,sha));
        CREATE TABLE IF NOT EXISTS leads(sha TEXT,anchor INTEGER,data TEXT,PRIMARY KEY(sha,anchor));
        CREATE TABLE IF NOT EXISTS statements(id TEXT PRIMARY KEY,version TEXT,data TEXT);
        """)
        log = events(root)
        stopped = {r['host'] for r in log if r['stop']}
        attachments = {}
        blobs = BlobStore(root/'objects')
        for r in log:
            if r['blob'] and r.get('content_type')=='image/jpeg':
                from PIL import Image
                from io import BytesIO
                with Image.open(BytesIO(blobs.get(r['blob']))) as im:
                    if im.format!='JPEG' or im.width*im.height>40000000:
                        raise ValueError('unsupported image')
                    im.verify()
                    attachments.setdefault(r['url'],[]).append(dict(sha=r['blob'],width=im.width,height=im.height))
        with db:
            for table in ('documents','originals','leads','statements'):
                db.execute('DELETE FROM '+table)
            for row in log:
                if not row['blob'] or row['content_type']!='text/html':
                    continue
                sha = row['blob']
                doc,links = parse(row['url'],blobs.get(sha))
                v = doc['version']
                db.execute('INSERT OR IGNORE INTO documents VALUES(?,?)',(v,json.dumps(doc)))
                db.execute('INSERT OR IGNORE INTO originals VALUES(?,?)',(v,sha))
                for lead in links:
                    lead['status']='站点已停' if urlsplit(lead['target']).hostname in stopped else '仅线索'
                    if urlsplit(lead['target']).hostname=='bit.ly':
                        lead['status']='短链未跟随'
                    if lead['target'] in attachments:
                        lead.update(status='原件已核验',attachments=attachments[lead['target']])
                    db.execute('INSERT OR IGNORE INTO leads VALUES(?,?,?)',(sha,lead['anchor'],json.dumps(lead)))
                for c in candidates(doc):
                    db.execute('INSERT OR IGNORE INTO statements VALUES(?,?,?)',(c['assertion'],v,json.dumps(c)))
        return {t:db.execute('SELECT count(*) FROM '+t).fetchone()[0]
                for t in ('documents','originals','leads','statements')}
    finally:
        db.close()


def audit(root,model=None):
    db = sqlite3.connect(root/'industry.sqlite')
    results = []
    try:
        for d,c,sha in db.execute("""SELECT documents.data,statements.data,sha FROM documents
          JOIN statements USING(version) JOIN originals USING(version) ORDER BY id,sha"""):
            doc,claim = json.loads(d),json.loads(c)
            if model and claim['model'].casefold()!=model.casefold():
                continue
            raw = BlobStore(root/'objects').get(sha)
            check,_ = parse(doc['url'],raw)
            i = claim['paragraph']
            if check!=doc or not check['paragraphs'][i].startswith(claim['quote'],claim['offset']):
                raise ValueError('locator mismatch')
            ps = doc.pop('paragraphs')
            results.append(dict(**doc,**claim,sha=sha,context=ps[max(0,i-1):i+2]))
        if model is None:
            for name,rows in [('review',results),('leads',[dict(sha=h,**json.loads(j)) for h,j in
                    db.execute('SELECT sha,data FROM leads ORDER BY sha,anchor')])]:
                (root/(name+'.jsonl')).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n'
                                                     for x in rows),encoding='utf8')
        return results
    finally:
        db.close()


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('--model')
    a = p.parse_args()
    if not a.model:
        print(build(a.root))
    for x in audit(a.root,a.model):
        print(x['model'],x['action'],x['date'],x['paragraph'],x['offset'],x['sha'][:12])

