from pathlib import Path
import csv,math
base=Path(__file__).resolve().parent
out=[]
for p in sorted((base/'data').glob('*.csv')):
 with p.open(encoding='utf-8-sig') as stream:
  head,*rows=csv.reader(stream)
 for line,row in enumerate(rows,2):
  def check(j,v,unit):
   out.append([p.name,line,row[0],head[j],row[j],format(v,'.12g'),format(v-float(row[j]),'.6g'),unit])
  if p.name.startswith('04c'):
   a,b,t=map(float,row[1:4])
   x=t/(1-b/a)
   y=t-x
   assert abs(x/a+y/b)<1e-14
   check(4,x,'D')
   check(5,y,'D')
   if row[6]:
    r=(x*float(row[6])/a+y*float(row[7])/b)/t
    check(8,r,'1')
    check(9,-1000*r/t,'mm 一阶 g−F 假设')
  elif p.name.startswith('05a'):
   check(4,(float(row[2])-1)/float(row[3]),'1 目录反算')
  elif p.name.startswith('05c'):
   g,f,d,c=map(float,row[1:5])
   check(5,(d-1)/(f-c),'1')
   check(6,f-c,'1')
   check(7,(g-f)/(f-c),'1')
  else:
   f,pixel=map(float,row[1:3])
   for j,w in enumerate([36,24,44,33],3):
    check(j,math.degrees(2*math.atan(w/(2*f))),'deg')
   check(7,math.degrees(pixel/1000/f)*3600,'arcsec/px')
   check(8,math.hypot(36,24)/2,'mm')
   check(9,math.hypot(44,33)/2,'mm')
with (base/'复算.csv').open('w',encoding='utf-8-sig',newline='') as stream:
 writer=csv.writer(stream)
 writer.writerow('文件 行 对象 字段 原值 复算 复算减原值 单位'.split())
 writer.writerows(out)
print(len(out))
for item in out:
 if abs(float(item[6]))>0.00005: print(item[2:7])
