from base import *
import pypdfium2 as pdf
from PIL import Image,ImageFont,ImageDraw,ImageOps
from collections import Counter
from urllib.parse import urlsplit
# 原交付各专题保留层级和不同版本的原始键。
for f in [N/'项目规范.md',N/'使用方法.md',N/'天虎专题大纲.md',A/'变更记录.md',R/'03_当前进度与续作指南.md',R/'02_文件路径与去重映射.csv',R/'01_原始交付总索引.csv']:
 p=Q/'规范与原索引'/f.name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,p)
for name in ['资料','独立提示词']:
 dest=Q/'依据'/name
 src=A/name if name=='资料' else next(N.glob('*/独立提示词'))
 shutil.copytree(src,dest,dirs_exist_ok=True)
for file in T.rglob('*'):
 if file.suffix in ('.md','.csv') and '00_目录说明' not in file.name:
  p=F/'00_企业调查'/file.relative_to(T);p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(file,p)
for name in ['事件台账','关系台账','图文台账','产品年表']:
 rr=[]
 for f in sorted(T.rglob('*'+name+'*.csv')):
  k=f.parts[2][3:6];data=rows(f)
  if not rr:rr=[['原模块']+data[0]+(['来源键','图源或页面'] if name=='图文台账' else [])]
  if name=='图文台账' and k=='T01':data=rows(next(T.rglob('06_历史图片*')))
  assert data[0]==rr[0][1:len(data[0])+1],(f,data[0])
  for r in data[1:]:rr.append([k]+r+['']*(len(rr[0])-len(r)-1))
 print(name,len(rr)-1,Counter(map(len,rr)))
 dump(H/(name+'.csv'),rr)
rr=[['模块','原键','题名或主体','网址或档案','发表或定位','性质与限制','原表路径']]
for f in sorted(T.rglob('*来源索引.csv')):
 k=f.parts[2][3:6]
 for x in rows(f)[1:]:
  a,b=x[:2]
  if k=='T01':c,d,e=x[5],x[2],x[3]+'。'+x[4]
  if k=='T02':c,d,e=x[2],x[4],x[3]
  if k=='T03':c,d,e=x[3],x[2],x[4]
  if k=='T04':c,d,e=x[2],x[3],'依原表'
  rr.append([k,a,b,c,d,e,f.relative_to(T).as_posix()])
dump(H/'T01至04来源索引.csv',rr)
print('来源',len(rr)-1)
for i,pat in enumerate(['04_企业主体*','06_五个*','07_历史报*','05a_玻璃*','05b_术语*','03a_逐样本*','06a_机械*','06b_故障*','06c_温漂*','04_人物记录*','07_价格证词*','05_原稿82*','06_新增配图*','05_跨品牌逐*','07_摄影像场*']):
 f=next(A.rglob(pat));shutil.copyfile(f,I/(f'{i+1:02d}_'+f.name.split('_',1)[-1]))
shutil.copyfile(next(T.rglob('博冠披露*')),I/'16_博冠披露明细.csv')
for k in ['01_图片总索引.csv','02_文献索引.csv','03_网页.csv']:shutil.copyfile(U/k,G/k)
for f in U.glob('网页原始源码/*.txt'):
 p=G/'原页存档'/f.name;p.parent.mkdir(exist_ok=True);shutil.copyfile(f,p)
# T07定位索引，来源字段保留原样
r0=rows(U/'01_图片总索引.csv')
rr=[r0[0]+['实际像素','清晰度初筛','初步用途','授权情况','联系表页','原件核查']]
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
out=G/'联系表';out.mkdir(exist_ok=True)
for j,r in enumerate(r0[1:]):
 f=U/r[4];n=j+1
 assert hashlib.sha256(f.read_bytes()).hexdigest()==r[5]
 im=Image.open(f)
 im.load()
 if j%30==0:sheet=Image.new('RGB',(5*250,6*171),'#e6e9e7');draw=ImageDraw.Draw(sheet)
 x=j%5*250;y=(j%30//5)*171;w,h=im.size
 size=f'{w}×{h}';mini=ImageOps.contain(im.convert('RGB'),(243,139))
 sheet.paste(mini,(x+(250-mini.width)//2,y+(141-mini.height)//2))
 draw.text((x+7,y+143),f'F{n:04d}   {size}',font=font,fill='#102233')
 label='长边不足800，仅作辨认' if max(im.size)<800 else '按最终图宽复核'
 rr.append(r+[size,label,'旧图候选' if n<83 else '末图候选' if n==83 else '待筛或同源版本','原档未附新增许可',f'{j//30+1:02d}','字节哈希一致，首帧可解码'])
 if j%30==29 or j==len(r0)-2:sheet.save(out/f'{j//30+1:02d}.jpg',quality=89)
dump(G/'T07_逐件图像核查.csv',rr)
r0=rows(U/'02_文献索引.csv');rr=[r0[0]+['页数复核','核查范围']]
for r in r0[1:]:
 f=U/r[4]
 assert hashlib.sha256(f.read_bytes()).hexdigest()==r[5]
 docu=pdf.PdfDocument(f)
 rr.append(r+[len(docu),'SHA256与档案相符，可读页数，详核见重点页记录'])
 docu.close()
dump(G/'T07_文献核查.csv',rr)
print('图库与文献校验通过')
