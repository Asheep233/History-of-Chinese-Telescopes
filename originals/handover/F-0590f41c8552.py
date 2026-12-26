from base import *
from collections import defaultdict
from urllib.parse import urlsplit,unquote
from PIL import Image
import json
parts=['','爱好者的第一支折射镜','海外订单、制造分工与自主品牌','玻璃、物镜与光学检测','大口径折射镜的目视观测','摄影系统与天虎产品线的演变']
chinese='〇一二三四五六七八九十'
def cn(n):return chinese[n] if n<=10 else '十'+chinese[n-10]
def part(n):return 1+(n>3)+(n>10)+(n>14)+(n>17)
def clean(s):
 s=re.sub(r'(?<=[\u3400-\u9fff]) +(?=[0-9a-zA-Z])|(?<=[a-zA-Z0-9]) +(?=[\u3400-\u9fff])','',s)
 return s.replace('；对公开论坛','。对公开论坛').replace('旧图','图').strip()
def normalize(url):
 parsed=urlsplit(url)
 host=parsed.netloc.lower().removeprefix('www.')
 path=unquote(parsed.path).rstrip('/')
 if 'imufu.cn' in host:
  m=re.search(r'(?:thread-|tid=)(\d+)',url)
  if m:return 'imufu.cn/'+m[1]
 if 'cloudynights.com' in host and (m:=re.search('/topic/(\\d+)',path)):return host+'/'+m[1]
 if host=='skyroveroptics.com' and '/products/' in path:path='/products/'+path.split('/products/')[-1]
 return host+path+('?' +parsed.query if parsed.query and not path.lower().endswith('.pdf') else '')
data={};raw={};ed={};titles={};keys={};sources={};pos={};snotes=defaultdict(list);files={}
basePat=re.compile(r'\[([A-Z]\d{3,4})\]')
for path in sorted(F.glob('0[1-5]*/来源.csv')):
 for r in rows(path)[1:]:
  assert len(r)==9 and r[0] not in sources,r
  if r[0]=='A111':r[1]='W03/N02，T07/C027，SW06'
  if r[0]=='A106':r[1]+='，T07/C015'
  if r[0]=='A107':r[1]+='，T07/C014'
  sources[r[0]]=r
def cite(key,n):
 r=sources[key]
 group=normalize(r[6]) if r[6].startswith('http') else key
 if group not in keys:keys[group]=len(keys)+1
 k=keys[group]
 pos[key]=k
 if key not in snotes[k]:snotes[k].append(key)
 if key not in data[n]:data[n].append(key)
 return k
def rep(s,n):
 def inner(m):return ''.join('['+str(k)+']'for k in dict.fromkeys(cite(k,n) for k in basePat.findall(m[0])))
 return re.sub(r'(?:\[[A-Z]\d{3,4}\])+',inner,s)
mod=rows(A/'模块表.csv')
changes=[['位置','总编处理','依据或影响']]
for n in range(1,20):
 path=next(F.glob('0[1-5]*/W%02d-01.md'%n));files[n]=path
 s=read(path).strip()
 bs=re.split(r'\n{2,}',s)
 titles[n]=clean(bs[0][2:])
 data[n]=[]
 if n==2:
  s=s.replace('特鲁索克的ED80单篇评测','2004年2月，特鲁索克的ED80单篇评测').replace('两个102毫米','两个102毫米').replace('几个人轮流看过，约好天黑后再来。','几个人轮流看过，还想在天黑后再看一次。')
 if n==4:
  s=s.replace(bs[2],'2003年冬的布法罗会刊，把ED80的制造和进口分别记在信达和Orion名下。在这两家公司的名字之间，有一批通常不会随镜寄给买家的文件。进口商要列出订购规格，谈妥交付批量，还要决定把哪些附件装在同一只箱子里。关于早年的交易，留存得较完整的是美国上市公司的年报。[S410][S412][S413]')
 if n==7:
  s=s.replace(bs[13],'在130毫米这一组，米德6000系列和Astro-Tech的AT130EDT都能查到910毫米的焦距。后一款在保留名称和焦距的情况下换过镜尾。第十三章再把两代实物的接口和所需的附件并列来看。[S481][S482]').replace('本章附录依次收录','书末的跨品牌索引依次收录')
 if n==10:
  s=s.replace(bs[6]+'\n\n'+bs[7],'第一章那张2010年12月的苏州促销单上，有两处各写了4,200元。第一处是102/500配EQ3-D的原价，第二处却是120/600配EQ3-D的特价。把两行前后的型号和列名裁掉，就可能把两种口径抄成同一笔交易。发布者还列了赠品，把两种星图和指南针都算进促销条件，旁边另附对应的网店链接。论坛在这里兼作橱窗和通往下单页面的入口。[S425]')
 if n==16:s=s.replace('图65　','图65　')
 if n==19:
  s=s.replace(bs[4],'第七章对照过这张内销目录中的六款折射镜。若改按随镜物件来排，70毫米的两支都进软包，80毫米的两支都装铝箱。再看支架，70毫米的两支都标了L形支架，80毫米只在碳管款下列明。箱内需要为哪些零件留位置，随口径和镜身版本一同变化。[B123]')
  s=s.replace('2023年12月15日，天虎发布180 APO PRO的投产消息，介绍三片气隔物镜，其中两片采用定制的超级ED玻璃。原焦焦比7，焦距1260毫米，另有为中画幅摄影安排的0.8倍减焦平场镜。','第十六章提到的180 APO PRO，另有一种摄影用法。天虎在2023年12月15日的英文公告中，把焦距1260毫米的F7物镜与一枚面向中画幅的0.8倍减焦平场镜配在一起。')
  s=s.replace('前面安吉观测用的是180 APO PRO，厂方还为这支镜子另行准备了这种摄影组合。','').replace('把两者配到一起，得到','按标称倍率计算，得到').replace('[B164][B163][B161]','[A106][B164][B163][B161]')
 if n in [2,4,7,10,19]:changes.append([f'第{n}章',{2:'标清单评月份，观星会不添加事先约定。',4:'接第3章，删减对会刊的复述。',7:'接口尺寸留给第13章，改引书末索引。',10:'去掉重复的促销表，转写两处4200元与网店渠道。',19:'按附件改写早期目录，回引第16章；回扣会刊。'}[n],'保留分稿，统编稿单存'])
 raw[n]=clean(s)
 ed[n]=rep(raw[n],n)
 assert not re.search(r'\[[A-Z]\d+',ed[n])
 mod[n][2]=titles[n];mod[n][-1]='分稿、统编与来源对应已存，内部审阅'
 for j,sec in enumerate(raw[n].split('\n## ')[1:],1):
  write(path.parent/'小节'/f'W{n:02}-{j:02}.md','# '+titles[n]+'\n\n## '+sec.strip()+'\n')
dump(H/'模块表.csv',mod);dump(H/'统编差异.csv',changes)
acc=[['全书号','章','分稿键','原键','作者','文献','日期','定位','网址','证据类型','使用边界']]
for n in data:
 for key in data[n]:acc.append([pos[key],f'W{n:02}']+sources[key])
dump(H/'正文引用映射.csv',acc)
dump(H/'全部来源与备查.csv',[['全书号','分稿键','原键','作者','文献','日期','定位','网址','证据类型','使用边界']]+[[pos.get(k,'备查')]+r for k,r in sources.items()])
def ref(k):
 rs=[sources[t] for t in snotes[k]]
 r=rs[0];a=r[2]+'，' if r[2] not in r[3] else ''
 loc='。'.join(dict.fromkeys(x[5] for x in rs if x[5]))
 return a+r[3]+'（'+r[4]+'）。'+loc.rstrip('。')+'。',r[6]
dump(H/'同源键合并.csv',[['统一号','各分稿键','定位','主链接']]+[[k,'、'.join(snotes[k]),*ref(k)]for k in snotes])
dump(H/'缺链与访问限制.csv',[acc[0]]+[r for r in acc[1:] if not r[8].startswith('http') or re.search('索引|打不开|失效|未读|封锁|检索|间接|未能|断链|镜像|回顾|摘要',r[9]+r[10])])
dump(H/'章节候选图位.csv',[['分项','章','图号','说明','作者','日期','类型','来源键','授权']]+[[path.parent.name[:2]]+r for path in sorted(F.glob('0[1-5]*/图位.csv'))for r in rows(path)[1:]])
print('引用',len(pos),len(snotes),len(acc)-1,'篇幅',sum(map(len,ed.values())))
print('合并多键',[(k,v) for k,v in snotes.items() if len(v)>1][:24])
print('未引用',len(set(sources)-set(pos)))

