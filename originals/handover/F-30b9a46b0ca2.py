from pathlib import Path
import csv,re,os,shutil,math,hashlib
R=Path('_史料')
Q=Path('中国望远镜往事')
T=next(R.glob('04_*'))
U=next(R.glob('05_*/*原包解压'))
N=next(R.glob('00_*规范'))
A=next(N.glob('*续作包*'))
P=Q/'分项/01_购买与观测'
def read(p):return p.read_text(encoding='utf-8-sig')
def rows(p):return list(csv.reader(p.open(encoding='utf-8-sig',newline='')))
def dump(p,r):
 p.parent.mkdir(exist_ok=True,parents=True)
 with p.open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(r)
def write(p,s):
 p.parent.mkdir(exist_ok=True,parents=True)
 p.write_text(s,encoding='utf-8')
F=Q/'分项'
H=Q/'共享台账'
G=Q/'图证'
O=Q/'合订'
I=Q/'附录'
for p in (H,G,O,I,P):p.mkdir(exist_ok=True,parents=True)
def img(n):return next(U.rglob('T07-F%04d_*'%n))
def doc(n):return next(U.rglob('T07-C%03d_*'%n))

