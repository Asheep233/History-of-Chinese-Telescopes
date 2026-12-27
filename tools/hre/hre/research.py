"""Private ESA research index. Rebuildable from append-only fetch events."""
import argparse
import hashlib
import json
import re
import sqlite3
from html.parser import HTMLParser
from pathlib import Path
from .archive import BlobStore
from .intake import URL, acquire

PAGE = 'https://esahubble.org/images/heic2607d/'
ALIASES = {'广域相机3':'Wide Field Camera 3','WFC3':'Wide Field Camera 3',
           '高级巡天相机':'Advanced Camera for Surveys','ACS':'Advanced Camera for Surveys',
           '哈勃':'Hubble'}


class Body(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ('style','script'):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ('style','script'):
            self.skip = max(0, self.skip-1)

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def clean(raw):
    parser = Body()
    parser.feed(raw)
    parser.close()
    return ' '.join(' '.join(parser.parts).split())


def key(*parts):
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False).encode()).hexdigest()


def connect(root):
    db = sqlite3.connect(root/'research.db')
    db.row_factory = sqlite3.Row
    db.executescript("""
    CREATE TABLE IF NOT EXISTS records(
      version TEXT PRIMARY KEY, source TEXT, sha TEXT, pointer TEXT,
      url TEXT, published TEXT, creator TEXT, credit TEXT, rights TEXT,
      title TEXT, body TEXT, parser TEXT);
    CREATE VIRTUAL TABLE IF NOT EXISTS idx USING fts5(title,body,tokenize='unicode61');
    CREATE TABLE IF NOT EXISTS claims(
      assertion TEXT PRIMARY KEY,event TEXT,version TEXT REFERENCES records(version),
      model TEXT,year TEXT,quote TEXT,offset INTEGER,mirror_sha TEXT,mirror_offset INTEGER);
    """)
    db.execute('pragma foreign_keys=on')
    return db


def rebuild(root, db):
    blobs = BlobStore(root/'objects')
    feeds, mirrors = {}, {}
    for line in (root/'events.jsonl').read_text(encoding='utf8').splitlines():
        row = json.loads(line)
        if not row.get('blob'):
            continue
        sha = row['blob']
        data = blobs.get(sha)
        if row['url'] == URL and row['content_type']=='application/json':
            feeds[sha] = json.loads(data)['Collections']
        elif row['url']==PAGE and row['content_type']=='text/html':
            mirrors[sha] = data.decode()
    with db:
        db.execute('DELETE FROM idx')
        for sha, items in feeds.items():
            for i, x in enumerate(items):
                ref = x.get('ReferenceURL')
                if not x.get('ID') or ref != f"https://esahubble.org/images/{x['ID']}/":
                    continue
                source = 'esa:'+x['ID']
                version = key(source,sha)
                raw = x.get('Description') or ''
                db.execute('INSERT OR IGNORE INTO records VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',
                    (version,source,sha,f'/Collections/{i}/Description',ref,x.get('PublicationDate'),
                     x.get('Creator'),x.get('Credit'),x.get('Rights'),x.get('Title'),clean(raw),'esa/1'))
                for other in re.finditer(r'Wide Field Camera 3(?:</a>)?, which replaced WFPC2 in (\d{4})',raw):
                    quote = other[0]
                    event = key('Hubble','replaced','WFPC2','Wide Field Camera 3')
                    db.execute('INSERT OR REPLACE INTO claims VALUES(?,?,?,?,?,?,?,?,?)',
                               (key(version,quote,str(other.start())),event,version,'Wide Field Camera 3',
                                other[1],quote,other.start(),None,None))
                for match in re.finditer(r'Hubble received a new imaging instrument in (\d{4}), the (Wide Field Camera 3)\.',raw):
                    quote, year, model = match[0],match[1],match[2]
                    event = key('Hubble','received',model)
                    mirror = next(((h,s.index(quote)) for h,s in mirrors.items()
                                   if ref==PAGE and quote in s),(None,None))
                    db.execute('INSERT OR REPLACE INTO claims VALUES(?,?,?,?,?,?,?,?,?)',
                               (key(version,quote,str(match.start())),event,version,model,year,
                                quote,match.start(),*mirror))
        db.execute('INSERT INTO idx(rowid,title,body) SELECT rowid,title,body FROM records')
    return dict(records=db.execute('SELECT count(*) FROM records').fetchone()[0],
                claims=db.execute('SELECT count(*) FROM claims').fetchone()[0])


def search(db, query):
    terms = query.strip().split()
    if not terms or len(query)>200 or not all(re.fullmatch(r'[\w-]+',t) for t in terms):
        raise ValueError('请用空格分隔型号或关键词')
    clauses = []
    for t in terms:
        alias = ALIASES.get(t.upper(),t)
        variants = sorted({t,alias} | {k for k,v in ALIASES.items() if v==alias})
        clauses.append('('+' OR '.join(f'"{v}"' for v in variants)+')')
    return [dict(r) for r in db.execute("""
        SELECT source,url,published,sha,pointer,snippet(idx,1,'[',']','…',24) AS excerpt
        FROM idx JOIN records r ON r.rowid=idx.rowid WHERE idx MATCH ?
        ORDER BY rank,source LIMIT 50""",(' AND '.join(clauses),))]


def export(db, root):
    import csv
    rows = [dict(r) for r in db.execute("""
       SELECT c.*,source,sha,pointer,url,published,creator,credit,rights,parser,
       CASE WHEN EXISTS(SELECT 1 FROM claims b WHERE b.event=c.event AND b.year<>c.year)
       THEN '冲突' ELSE '待审核' END AS state,
       'ESA/Hubble' AS source_group,'官方图片说明，仅限原句所述接收或替换年份，不能推定交付或首光' AS scope
       FROM claims c JOIN records USING(version) ORDER BY assertion""")]
    folder = root/'review'
    folder.mkdir(exist_ok=True)
    with (folder/'claims.jsonl').open('w',encoding='utf8') as f, (folder/'claims.tsv').open('w',encoding='utf-8-sig',newline='') as t, (folder/'claims.md').open('w',encoding='utf8') as m:
        print('# 私有候选审核',file=m)
        if rows:
            writer = csv.DictWriter(t,fieldnames=list(rows[0]),delimiter='\t')
            writer.writeheader()
        for row in rows:
            print(json.dumps(row,ensure_ascii=False),file=f)
            writer.writerow({k:("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v) for k,v in row.items()})
            print(f"\n## {row['model']} · {row['state']}\n\n{clean(row['quote'])}\n\n{row['url']} · {row['pointer']} + {row['offset']}\n\nSHA256 {row['sha']}\n\n{row['scope']}",file=m)
    return len(rows)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('action',choices=['feed','detail','rebuild','search','export'])
    p.add_argument('query',nargs='?',default='')
    a = p.parse_args()
    if a.action in ('feed','detail'):
        print(acquire(a.root, URL if a.action=='feed' else PAGE))
        return
    db = connect(a.root)
    try:
        result = {'rebuild':lambda:rebuild(a.root,db),'search':lambda:search(db,a.query),
                  'export':lambda:export(db,a.root)}[a.action]()
        print(json.dumps(result,ensure_ascii=False))
    finally:
        db.close()


if __name__ == '__main__':
    main()
