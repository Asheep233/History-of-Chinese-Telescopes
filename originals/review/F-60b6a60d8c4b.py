"""SI交叉校验。python si.py；同一初审的第二算法，不能充作另一位复核人。"""
from math import sin,cos,pi
import csv
R=list(csv.reader(open('复算.csv',encoding='utf-8-sig')))[1:]
def gap(b,d,ab,ad,tb,td):
 return ((b*(1+ab*tb)-d*(1+ad*td))-(b-d))/2
r=[]
def check(n,v,scale):
 orig=float(R[n-1][3])*scale
 assert abs(orig-v)<1e-14+1e-12*abs(v)
 r.append([n,R[n-1][1],v,orig,v-orig])
for n,a in [(1,14.3e-6),(5,14.5e-6)]:
 b=d=.15;t=-20
 m=b*(1+23e-6*t)-b
 l=d*(1+a*t)-d
 for j,v in enumerate([l,m,m-l,gap(b,d,23e-6,a,t,t)]):check(n+j,v,1e-6)
for j,d in [(9,.08),(11,.15)]:
 q=gap(d,d,23e-6,13e-6,20,20)
 check(j,q*2,1e-6);check(j+1,q,1e-6)
assert gap(.15,.15,23e-6,23e-6,-20,-20)==0
assert gap(.15,.15,11e-6,14.3e-6,-20,-20)>0
assert gap(.15,.15,23e-6,14.3e-6,0,0)==0
check(46,.7*(1-23e-6*10)-.7,1e-6)
for i,a in enumerate([.0004,.0027,.0078]):check(33+i*2,a,.001)
for i,l in [(58,.1),(59,.2),(60,0),(68,.5)]:check(i,19.62*l,1)
a=pi/3600
h=.036*sin(a)/cos(a)
check(82,h,1e-6);check(83,h/5,1e-6)
check(93,.09378-.07508,.001)
with open('SI交叉.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['复算行序从1起','量','SI重算','原式转SI','残差SI']);w.writerows(r)
print(len(r))
