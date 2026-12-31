from pathlib import Path
import csv, re, hashlib
from collections import Counter, defaultdict
root=Path(__file__).resolve().parents[1]
errors=[];seen={};ids=set()
def check(ok,msg):
 if not ok: errors.append(str(msg))
def rows(name):
 with (root/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
index=rows('inventory/originals.csv')
expected={r['file_id']:int(r['bytes']) for r in rows('inventory/files.csv')}
check(len(index)==len(expected) and {r['file_id'] for r in index}==set(expected),'original IDs')
by_path={r['repo_path']:r for r in index}
check(len(by_path)==len(index),'duplicate original paths')
for path in by_path:
 check((root/path).is_file() and root in (root/path).resolve().parents,path)
for f in root.rglob('*'):
 rel=f.relative_to(root)
 if not f.is_file() or '.git' in rel.parts or '__pycache__' in rel.parts:continue
 h=hashlib.sha256(f.read_bytes()).hexdigest()
 check(h not in seen,(rel,seen.get(h)));seen[h]=rel
 if rel.as_posix() in by_path:
  r=by_path[rel.as_posix()]
  key=r['file_id']
  original=r['sha256']
  public=original
  if key=='F-89354f6e03eb':
   check(original=='89354f6e03eb1b637fc945bc32519e511c6233f2b3abcdf7c2a2ee29d5dbb1b1',key)
   public='7e213dedd12c5e7113c949e337fa224e3da6777ff9e3ab520c1f35ad2f72992f'
  check(h==public and key=='F-'+original[:12] and f.stat().st_size==expected[key],rel)
  if rel.parts[0]=='originals':continue
 if rel.as_posix() in {'originals/来源映射.csv','originals/同名异版.csv','originals/输入清单.csv'}:continue
 # HRE is source code, not a historical archive. Exact source/fixture exceptions only.
 # No runtime data, private directories, raw archives or arbitrary HTML are allowed.
 hre_assets = {
  'tools/hre/HRE.cmd', 'tools/hre/pyproject.toml',
  'tools/hre/hre/demo_data/index.html', 'tools/hre/hre/demo_data/thread.html',
  'tools/hre/hre/demo_data/catalog.html', 'tools/hre/hre/demo_data/config.json',
 }
 check(all(re.fullmatch(r'[A-Za-z0-9_.-]+',part) and (not part.lower().startswith(('.env','private','archive')) or (rel.as_posix() == 'tools/hre/hre/archive.py' and part == 'archive.py')) for part in rel.parts),rel)
 check(f.suffix.lower() in ['.py','.csv','.md','.yml','.cff','.txt'] or f.name in ['.gitignore','.gitattributes'] or rel.as_posix() in hre_assets,rel)
 check(f.stat().st_size<5*1024**2,rel)
 if f.suffix=='.md':
  for ref in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',f.read_text(encoding='utf8')):
   if ref.startswith(('http://','https://','#')):continue
   target=(f.parent/ref.split('#')[0]).resolve()
   check(root in target.parents and target.exists(),(rel,ref))
files=rows('inventory/files.csv')
refs={r['file_id'] for r in files}
check(len(files)==len(refs) and all(re.fullmatch('F-[0-9a-f]{12}',x) for x in refs),'file ids')
# Check both views of each source, including repeated uses of one file.
by_id={r['file_id']:r for r in index}
inputs=rows('originals/输入清单.csv')
origins=rows('research/origins.csv')
members=rows('originals/来源映射.csv')
packages=defaultdict(list)
counts=Counter()
check(len(origins)==len(members),'source mapping length')
for line,(origin,member) in enumerate(zip(origins,members),2):
 no,key=origin['source_no'],origin['file_id']
 if key not in by_id:
  check(False,('unknown source ID',line))
  continue
 record=by_id[key]
 fields=(no,origin['member_path'],record['archive_path'],record['sha256'],str(expected[key]))
 check(fields==tuple(member[k] for k in ('来源号','原位置','唯一存放路径','SHA256','字节数')),('source mapping',line))
 packages[no].append(key)
 counts[key]+=1
check(len(inputs)==len(packages) and {r['来源号'] for r in inputs}==set(packages),'source numbers')
for row in inputs:
 keys=packages[row['来源号']]
 check(len(keys)==int(row['展开条数']) and len(set(keys))==int(row['包内唯一数']),('source counts',row['来源号']))
for row in files:
 check(counts[row['file_id']]==int(row['occurrences'])>0,('occurrences',row['file_id']))
for f in (root/'data').glob('*.csv'):
 for row in rows(f):
  check(None not in row and None not in row.values(),f)
  k=row['id'];check(k and k not in ids,k);ids.add(k)
  check(row['file_id'] in refs,k)
images=rows('data/images.csv')
check(len(set(r['image_id'] for r in images))==len(images),'image ids')
chapters=rows('data/chapters.csv')
check([int(c['title'][:2]) for c in chapters if re.match(r'^\d\d\s',c['title'])]==list(range(1,20)),'chapters')
for r in rows('data/reviews.csv'):
 check(any(c['title']==r['chapter'] and int(c['start'])<=int(r['page'])<=int(c['end']) for c in chapters),r['id'])
for r in rows('data/claims.csv'):
 check(all(k in ids for k in r['records'].split('|')),r['id'])
if errors:raise SystemExit(str(errors[:15]))
print('PASS',len(seen),'files',len(refs),'archive IDs',len(ids),'data records')
