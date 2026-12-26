from pathlib import Path
import csv, math, html
P=Path(__file__).parent

def table(name,head,rows):
    with (P/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(head);w.writerows(rows)

focus=[('SW150普消','2010-44001',0,-490,420,'C：原稿p33图38'),('SW80ED','2014-20003',0,-160,-110,'C：原稿p33图38'),('Esprit150','2012-03001',0,0,-10,'C：原稿p33图38'),('TS150/1000','2016-40002',0,-20,10,'A：原件p17')]
table('04a_三色焦移.csv',['样品','报告','原表红635 µm','原表绿543 µm','原表蓝473 µm','归一红µm','归一绿µm','归一蓝µm','最大跨度µm','证据'],[(n,id,r,g,b,0,g-r,b-r,max(r,g,b)-min(r,g,b),s) for n,id,r,g,b,s in focus])
table('04b_几何成本尺度.csv',['口径mm','几何面积cm²','面积比80','等比体积比80','550nm Rayleigh角秒','假定系数差10ppm/K与20K直径差µm'],[(d,round(math.pi*d*d/400,3),round((d/80)**2,4),round((d/80)**3,4),round(1.22*550e-6/d*206265,4),round(d*.2,2)) for d in [80,100,130,155,180,203]])
table('04c_双片推导.csv',['正片','V1','V2','总Φ D','Φ1 D','Φ2 D','P1','假设P2','ΔΦ/Φ','Δf mm'],[(n,v,60,1,v/(v-60),-60/(v-60),p,q,(p-q)/(v-60) if p is not None else '',-1000*(p-q)/(v-60) if p is not None else '') for n,v,p,q in [('FPL51',81.54,None,None),('FPL53',94.93,.534,.55),('FPL53',94.93,.534,.535)]])
# 自绘矢量图：不使用第三方波前图片
G=P/'图表';G.mkdir(exist_ok=True)
def svg(name,title,sub,body,h=390):
    (G/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{h}" viewBox="0 0 900 {h}"><rect width="900" height="{h}" fill="#f7f9f8"/><g font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif" fill="#173849"><text x="35" y="40" font-size="23" font-weight="bold">{title}</text><text x="35" y="67" font-size="14">{sub}</text>{body}</g></svg>',encoding='utf-8')
body=''; x=lambda z: 535+z*.61
for z in [-500,-250,0,250,500]:
    body+=f'<path d="M{x(z)} 100V320" stroke="#cad7d9"/><text x="{x(z)}" y="344" text-anchor="middle" font-size="14">{z}</text>'
for i,(n,_,r,g,b,s) in enumerate(focus):
    y=125+i*56; body+=f'<text x="35" y="{y}" font-size="16">{n}</text><text x="35" y="{y+19}" font-size="12">{"原报告" if i==3 else "旧稿转录·待核"}</text>'
    for val,dy,col in [(g,-6,'#17836a'),(b,8,'#407bb2')]:
        body+=f'<path d="M{x(0)} {y+dy}H{x(val)}" stroke="{col}" stroke-width="4"/><circle cx="{x(val)}" cy="{y+dy}" r="5" fill="{col}"/>'
body+='<text x="570" y="90" fill="#17836a" font-size="14">绿543 nm</text><text x="690" y="90" fill="#407bb2" font-size="14">蓝473 nm</text><text x="535" y="369" text-anchor="middle" font-size="14">相对635 nm红光焦点 / μm</text>'
svg('D图01_焦移.svg','四支镜子的三色最佳焦点','前三组为旧稿转录；TS为原报告核验。正负沿原表。',body)
ts=[('红·到货',.886),('红·对准后',.910),('红·最佳焦点',.971),('绿·WFE',.933),('绿·最佳焦点',.965),('蓝·WFE',.801),('蓝·最佳焦点',.897)]
body=''
for i,(n,v) in enumerate(ts):
    y=98+i*37; body+=f'<text x="35" y="{y+16}" font-size="15">{n}</text><rect x="210" y="{y}" width="600" height="19" fill="#dfe7e7"/><rect x="210" y="{y}" width="{600*v}" height="19" fill="{"#a44941" if i<3 else "#17836a" if i<5 else "#407bb2"}"/><text x="830" y="{y+15}" font-size="14">{v:.3f}</text>'
svg('D图02_TS波前.svg','TS 150/1000：同一报告的不同栏位','2016-40002 pp.6,7,10,13；非同一处理模式，不可拼成宽带成绩。',body)
body=''
for i,d in enumerate([80,100,130,155,180,203]):
    y=100+i*43;a=(d/80)**2;v=(d/80)**3
    body+=f'<text x="35" y="{y+15}" font-size="15">{d} mm</text><rect x="145" y="{y}" width="{35*a}" height="12" fill="#17836a"/><text x="{151+35*a}" y="{y+10}" font-size="12">{a:.2f}×</text><rect x="145" y="{y+16}" width="{35*v}" height="12" fill="#407bb2"/><text x="{151+35*v}" y="{y+27}" font-size="12">{v:.2f}×</text>'
body+='<text x="600" y="90" fill="#17836a" font-size="14">面积比</text><text x="710" y="90" fill="#407bb2" font-size="14">等比体积比</text>'
svg('D图03_尺度.svg','口径变大，几何尺度如何增长','80 mm为1；假定厚度等比放大。不是毛坯实际用量或成本曲线。',body)
