"""python restore.py 0   恢复指定来源到新目录"""
import csv,sys,hashlib
from pathlib import Path
base=Path(__file__).resolve().parent
with (base.parent/'inventory/originals.csv').open(encoding='utf-8-sig',newline='') as index:
 paths={r['archive_path']:r['repo_path'] for r in csv.DictReader(index)}
i=int(sys.argv[1])
rows=[r for r in list(csv.reader((base/'来源映射.csv').open(encoding='utf-8-sig')))[1:] if int(r[0])==i]
if not rows: raise SystemExit('请查看输入清单中的来源号')
root=base.parent/('恢复_'+str(i))
root.mkdir()
for _,name,p,h,size in rows:
 dest=root/name.replace('!/','_展开/')
 src=base.parent/paths[p]
 if root not in dest.resolve().parents or base.parent not in src.resolve().parents:raise ValueError(name)
 b=src.read_bytes()
 if h=='89354f6e03eb1b637fc945bc32519e511c6233f2b3abcdf7c2a2ee29d5dbb1b1':
  print('WARNING: F-89354f6e03eb public redaction; original bytes unavailable',file=sys.stderr)
  h='7e213dedd12c5e7113c949e337fa224e3da6777ff9e3ab520c1f35ad2f72992f'
 if hashlib.sha256(b).hexdigest()!=h:raise ValueError(p)
 dest.parent.mkdir(parents=True,exist_ok=True)
 with dest.open('xb') as f:f.write(b)
print(len(rows))
