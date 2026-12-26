from math import *
from scipy.special import jn_zeros,j0,j1
import csv
from pathlib import Path
def save(name,h,rows):
 with open(Path(__file__).with_name(name+'.csv'),'w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(rows)
x=jn_zeros(1,1)[0]; k=x/pi
print('圆孔系数、首暗环内能量',k,1-j0(x)**2-j1(x)**2)
def calc(D,N,l):
 return D,N,l,k*l*.001*N,2*k*l*.001*N,k*l*.001*206.264806/D,116/D,1e6/l/N,2*l*.001*N*N
save('圆孔','D_mm N λ_nm 半径μm 直径μm 瑞利角秒 道威斯角秒 非相干截止lp每mm 单侧四分之一波焦深μm',[calc(d,n,l) for d,n in [(80,7.5),(150,7.5),(150,5),(150,8),(180,7)] for l in [473,543,550,635]])
# t=rho² 对面积均匀，W=a(t²-t+1/6) 为去活塞、去最小方差离焦的球差，波为单位
import numpy as np
t=(np.arange(100000)+.5)/100000
for a in (0,1,2):
 W=a*(t*t-t+1/6)
 print(a,W.std(),abs(np.exp(2j*pi*W).mean())**2)
save('瑞利复算','D_mm 瑞利角秒 Dawes角秒 面积比80 体积比80',[(d,calc(d,8,550)[5],116/d,(d/80)**2,(d/80)**3) for d in (80,100,150,155,180,185,203)])
def fov(w,f):return degrees(2*atan(w/(2*f)))
save('视场复算','焦距mm 像元μm 角秒每像元 视场36 24 44 33 19.2 13',[(f,u,206.264806*u/f,*[fov(w,f) for w in (36,24,44,33,19.2,13)]) for f,u in [(f,3.76) for f in (250,265,350,400,450,450,528,550,600,624,650,992,998,1008,1050,1240,1260,910,618.6)]+[(1240,4.63),(350,36000/5496),(350,7.8)]])
h=36000*tan(radians(.05))
print('p17',900/3.5,900/6,'p22',(6.4/4)**2,'p77',[(50/n,2*k*.55*n) for n in [5,9]])
print('p84/87',exp(-(2*pi/14)**2),'p94',.980-.883,'p95',1260/5,180/252,1260*.8)
print('p98',(203/185)**2-1,23.5/17.2-1,'p101',hypot(36,24)/2,hypot(44,33)/2,'p102',sqrt(.6),1/.6,'p108',h,h/5,h/5/3.76,h/2,h/10,'p109',1/.8,1/.8**2)
for arr in [[0,-490,420],[0,-160,-110],[0,0,-10],[0,-20,10],[0,-20,0]]:print(arr,max(arr)-min(arr))
for l,r,v in [(532,.023,.148),(632.8,.056,.359)]:print('155',l,l*r,l*v)
# 页次按 PDF，从上至下录入 RMS/PV，单位nm
data={20:([4,6,9],[43,57,78],[173,234,340],[874,761,429]),21:([4,5,8,8,11,11],[37,26,28,21,27,22],[162,131,122,123,133,129],[872,934,901,944,876,918]),22:([4,7,11,15,16,17],[52,32,39,64,39,24],[220,156,153,264,162,125],[763,873,761,667,817,870]),23:([6,7,7,10,10,13,13],[41,31,17,23,16,39,25],[155,127,116,99,98,152,138],[886,910,971,933,965,801,897]),39:([6,9,12],[24,15,13],[104,71,59],[947,972,972])}
rows=[]
for j,cols in data.items():
 for i,(p,r,v,s) in enumerate(zip(*cols)):
  m=i-(j==23)
  l=[635,543,473][max(0,m//2) if j in (21,23) else i%3]
  state={20:'原报告§1',21:['WFE','最佳'][i%2],22:['裸镜','加校正镜'][min(i//3,1)],23:'到货' if i==0 else ['对准后WFE','最佳'][m%2],39:'全瞳§3'}[j]
  a=exp(-(2*pi*r/l)**2)
  rows.append([f'C{j:03}',p,state,l,r,v,s/1000,a,a-s/1000])
save('报告复核','T07编号 PDF页 状态 波长nm RMS_nm PV_nm 报告S 指数估算 估算减报告',rows)
# 等大相反的横移，频率为0.25周期/像素，位移正负1像素
print('两色OTF模均值与合成模',1,abs(np.cos(2*pi*.25)))
for d in [80,150]:
 u=.55e-3*206265/d # 1周期/角秒相对截止
 print(d,u,0 if u>=1 else 2/pi*(acos(u)-u*sqrt(1-u*u)))
for v in (81.54,94.93):
 print('p73',v/(v-60),-60/(v-60))
for p in (.55,.535):print('p74',-1000*(.534-p)/(94.93-60))
for f,d in [(1000,120),(900,80),(1000,102),(1000,150),(600,80),(900,100)]:print('N',f/d)
for f,e in [(600,9),(900,9),(600,15),(900,18)]:print('倍率',f/e)
si=[]
def record(pg,label,val,unit,factor,shown):
 si.append([pg,label,val,unit,val*factor,shown,val*factor-shown,.5*10**(-len(str(shown).partition('.')[2]))])
for d,y in [(80,1.73),(100,1.38),(150,.92),(155,.89),(180,.77),(185,.75),(203,.68)]:
 record({80:84,100:16,150:84,155:93,180:95,185:98,203:98}[d],'Rayleigh D='+str(d)+'mm',asin(k*550e-9/(d*.001)),'rad',180*3600/pi,y)
for n,a,b in [(5,10,6.7),(9,5.6,12.1)]:
 record(77,'离焦直径 F'+str(n),50e-6/n,'m',1e6,a)
 record(77,'暗环直径 F'+str(n),2*k*550e-9*n,'m',1e6,b)
record(87,'σ=λ/14',exp(-(2*pi/14)**2),'1',1,.82)
z=.036*tan(radians(.05))
for lab,x,y in [('端差',z,31.4),('端焦直径',z/5,6.28),('中心焦直径',z/10,3.14),('半跨度',z/2,15.7)]:record(108,lab,x,'m',1e6,y)
for f in [250,265,350,400,450,528,550,624,650,992,998,1008,1050,1240,1260]:
 for w in [36,24,44,33]:
  record(100 if f<=624 else 101,str(f)+'mm 宽'+str(w),2*atan(w*.001/(2*f*.001)),'rad',180/pi,round(fov(w,f),2))
 record(100 if f<=624 else 101,str(f)+'mm 采样',3.76e-6/(f*.001),'rad/px',180*3600/pi,round(206.264806*3.76/f,2))
assert all(abs(r[-2])<=r[-1] for r in si)
save('SI复算','页 项 SI值 SI单位 显示值未舍入 目标舍入值 显示差 半末位',si)
