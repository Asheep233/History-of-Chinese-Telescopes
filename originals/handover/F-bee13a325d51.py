#!/usr/bin/env python3
"""恢复总归档内因内容去重省略的文件路径。离线运行，不覆盖原有文件。"""
from pathlib import Path
import csv, hashlib, shutil, sys
root=Path(__file__).resolve().parent
index=root/'02_文件路径与去重映射.csv'
with index.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
# Validate each unique stored file before copying; cache verified source digests.
def safe(rel):
    p=(root/rel).resolve()
    if not p.is_relative_to(root): raise ValueError(f'Unsafe path: {rel}')
    return p
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
checked=set(); copied=0; conflicts=[]
for r in rows:
    src=safe(r['实际储存路径']); dst=safe(r['完整逻辑路径']); h=r['SHA256']
    if src not in checked:
        if not src.is_file() or digest(src)!=h: raise RuntimeError(f'缺失或校验失败: {src}')
        checked.add(src)
    if dst==src: continue
    if dst.exists():
        if not dst.is_file() or digest(dst)!=h: conflicts.append(str(dst))
        continue
    dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src,dst); copied+=1
print(f'已校验 {len(checked)} 份唯一文件；补齐 {copied} 个重复路径。')
if conflicts:
    print('以下现有文件内容不同，未覆盖：'); print('\n'.join(conflicts)); sys.exit(1)
print('完整逻辑文件结构已恢复。')
