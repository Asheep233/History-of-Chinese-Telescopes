"""Standalone plate companion. Local images only. All record text is inserted through the DOM."""

TEMPLATE = r"""<!doctype html>
<html lang="zh-Hans"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src file:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>图版核对 · 从 80ED 到 180SAW</title>
<style>
:root{--ink:#172e2a;--muted:#506560;--rule:#d2ddd7;--paper:#fbfcf9;--rose:#943d24;--night:#133c35;
--accent:#066553;--wash:#edf4ef;--sand:#faf2e2;--serif:"Source Han Serif SC","Noto Serif CJK SC","SimSun",serif;
--mono:Consolas,monospace}
*{box-sizing:border-box}
body,h1,h2,h3,p,figure{margin:0}
body{font:15px/1.65 "Microsoft YaHei UI","PingFang SC",sans-serif;background:var(--paper);color:var(--ink);
overflow-wrap:anywhere;font-variant-numeric:tabular-nums}
button,input,select{color:inherit;font:inherit}
button,select,summary{cursor:pointer}
button,select,input{border:1px solid var(--rule);border-radius:6px;padding:6px 11px;background:white}
button:hover:not(:disabled),button[aria-pressed=true]{color:var(--accent);border-color:#79a090;background:var(--wash)}
button:disabled{opacity:.4;cursor:default}
:focus-visible{outline:3px solid #dc872c;outline-offset:2px}
a{color:var(--accent);text-decoration-color:#82b6a6;text-underline-offset:4px}
a:hover{text-decoration-thickness:2px}
[hidden]{display:none!important}
svg{display:block;flex:none}
small,.quiet{font-size:13px;color:var(--muted)}
.mono{font:13px/1.55 var(--mono)}
.line{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px}
.between{justify-content:space-between}
#shell{height:100dvh;display:grid;grid-template-rows:auto minmax(0,1fr)}
header{padding:13px 24px;background:var(--night);color:#fff;display:flex;justify-content:space-between;align-items:center;gap:14px}
header small{color:#d7e7e0;display:block}
header a{color:#f6f9f4;text-decoration-color:#9bbab3}
header button{background:#f9e7c4;color:var(--night);border:0;font-weight:600;padding:6px 14px}
header h1{font-weight:600;font-size:21px;letter-spacing:.08em;line-height:1.35}
#brand{display:flex;align-items:center;gap:13px}
#brand svg{color:#f1c785}
#work{display:grid;grid-template-columns:clamp(270px,24%,340px) minmax(0,1fr);min-height:0}
aside{display:flex;flex-direction:column;background:white;border-right:1px solid var(--rule);min-width:0;min-height:0}
.filters{padding:16px 16px 9px;border-bottom:1px solid var(--rule)}
.filters>input,.filters>select{width:100%;margin-bottom:8px;font-size:14px}
.filters>input{padding:9px 11px;background:#f7faf7;font-size:15px}
.slim{font-size:13px;padding:4px 8px}
.textbtn{border:0;background:none;color:var(--accent);font-size:13px;padding:3px 0}
#results{min-height:0;overflow:auto;overscroll-behavior:contain;padding:4px 7px}
.pick{display:flex;align-items:center;text-align:left;gap:11px;width:100%;padding:9px 10px;border:1px solid transparent;min-width:0}
.pick[aria-current=true]{background:#e1f0e9;box-shadow:inset 3px 0 var(--accent);color:var(--night)}
.thumb{flex:none;width:70px;height:48px;object-fit:contain;background:#eef1ef;border:1px solid #e2e8e1;border-radius:3px}
.entry{flex:1;min-width:0}
.snip{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;line-height:1.5;font-size:13px}
.locator{display:flex;align-items:center;justify-content:space-between;gap:6px;color:var(--muted);font-size:12px}
.locator b{font-size:14px;color:var(--accent)}
.omitted .locator b,.warn{color:var(--rose)}
#desk,#sheet{overflow:auto;min-height:0;scrollbar-gutter:stable}
.wrap{max-width:1220px;margin:auto;padding:20px clamp(20px,2.6vw,42px) 48px}
#sheet .wrap{max-width:1080px}
.headrow h2{font-size:23px;letter-spacing:.025em}
.jump{display:flex;gap:6px;align-items:center}
.jump button{padding:3px 13px;font-size:18px}
.tool{font-size:14px}
.tool a{padding:3px 0}
.stage{margin-top:15px}
.paper{min-height:170px;display:grid;place-items:center;background:#e9eeeb;border:1px solid #dbe3dd;
border-radius:7px 7px 0 0;position:relative;overflow:hidden;padding:12px}
.frame{position:relative;display:block;line-height:0;max-width:100%;max-height:46vh;box-shadow:0 2px 12px #142a2612}
.frame img{max-width:100%;max-height:46vh;display:block;object-fit:contain;width:100%;height:100%;background:white}
.frame.error{display:grid;line-height:1.5;place-items:center}
#bounds{position:absolute;inset:0;pointer-events:none}
.rect{position:absolute;box-shadow:0 0 0 2px #ed982e,0 0 0 3px #543408,0 0 0 3000px #13292544}
.guide{position:absolute;width:0;border-left:2px dashed #f3bb4e;top:8%;bottom:3%;pointer-events:none}
.guide.word{border-color:#fd8876;top:77%}
.framebar{display:flex;justify-content:space-between;gap:8px;align-items:center;flex-wrap:wrap;
background:#f0f4ef;padding:7px 13px;border:1px solid #dbe3dd;border-top:0;color:var(--muted);font-size:13px;border-radius:0 0 7px 7px}
.caption{display:grid;grid-template-columns:auto minmax(0,1fr);gap:12px;padding:16px 0 11px}
.caption p{font-family:var(--serif);font-size:18px;line-height:1.65}
.caplabel{font-size:13px;font-weight:600;color:var(--muted);padding-top:4px}
.advice{padding:10px 15px;background:var(--sand);border-left:3px solid #b66d2d;color:#653e1b;font-size:14px}
.advice b{margin-right:10px}
.segment{border-bottom:1px solid var(--rule);display:flex;gap:clamp(10px,2.2vw,30px);margin:14px 0}
.segment button{background:none;border:0;border-radius:0;border-bottom:3px solid transparent;color:var(--muted);padding:7px 2px}
.segment button[aria-pressed=true]{font-weight:600;color:var(--accent);border-color:var(--accent);background:none}
.partbtn{min-width:66px;font-size:14px}
.partbtn[aria-pressed=true]{font-weight:600;box-shadow:inset 0 -2px var(--accent)}
.section{padding:13px 0;border-bottom:1px solid var(--rule)}
.section:last-child{border-bottom:0}
.section p{margin-top:6px}
.section h3,h3{font-weight:600;font-size:16px}
.section .line a{font-size:14px}
.resources{margin-top:10px;font-size:14px}
.split{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.reference,.proposed{border-top:2px solid var(--rule);padding:9px 12px;background:#f2f5f2;font-family:var(--serif);font-size:17px}
.proposed{border-color:#65a48b;background:var(--wash)}
.reference strong,.proposed strong{display:block;color:var(--muted);font:600 13px/1.6 "Microsoft YaHei UI",sans-serif}
mark{background:#f7d9a8;color:#503213;border-radius:2px}
.proposed mark{background:#bee4d1;color:#133f32}
details{margin-top:10px}
summary{color:var(--accent);font-size:14px}
details>p{margin-top:6px}
#sheet .headrow{border-bottom:1px solid var(--rule);padding-bottom:16px}
#report{margin:12px 0}
#report .line{margin:7px 0}
#picked{margin:12px 0 16px}
#picked button{padding:4px 9px}
.primary,button.primary[aria-pressed=true]{color:white;background:var(--accent);border-color:var(--accent)}
.dot{display:inline-block;margin-left:5px;font:600 13px var(--mono)}
.empty{padding:24px 14px;color:var(--muted)}
.explain{font-size:14px;margin:12px 0;color:var(--muted)}
.facts{background:var(--wash);padding:12px 16px;margin:12px 0;border-radius:6px}
.figline{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.figurecode{color:var(--accent);font:600 13px var(--mono);margin-left:3px}
.drawing{display:grid;grid-template-columns:minmax(180px,240px) minmax(180px,1fr);align-items:center;gap:14px}
.drawing svg{max-width:240px;width:100%;height:auto}
.drawing input{accent-color:var(--accent);display:block;width:100%}
@media(max-width:970px){
#work{grid-template-columns:243px minmax(0,1fr)}
.thumb{width:56px;height:42px}.pick{gap:7px;padding:8px}
.wrap{padding:16px 18px 40px}.split{grid-template-columns:1fr;gap:9px}
.headrow{align-items:start}.filters{padding:11px 10px 7px}
}
@media(max-width:735px){
header{padding:10px 14px;gap:9px;flex-wrap:wrap}header h1{font-size:19px}
header small{display:none}header button,header a{font-size:13px}#brand svg{width:29px;height:29px}
#brand{gap:7px}#work{display:grid;grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(0,1fr)}
.filters{display:grid;gap:7px;grid-template-columns:1fr 1fr;padding:9px 12px}
.filters>input,.filters>select{margin:0;min-width:0;font-size:14px;padding:6px}
#results{display:flex;overflow:auto;border-bottom:1px solid var(--rule);padding:3px 8px}
.pick{min-width:180px;width:180px;padding:4px 6px;flex:none}
.pick[aria-current=true]{box-shadow:inset 0 -3px var(--accent)}
.snip{-webkit-line-clamp:1}.thumb{width:48px;height:34px}
aside{border-right:0}.drawing{grid-template-columns:1fr}#desk{scrollbar-gutter:auto}
.wrap{padding:11px 14px 36px}.headrow h2{font-size:20px}.headrow{gap:8px}.paper{padding:7px;min-height:90px}
.caption{grid-template-columns:1fr;gap:2px;padding:8px 0 12px}.caption p{font-size:16px}
.segment{gap:13px;flex-wrap:wrap}.segment button{font-size:14px;line-height:1.4}
#sheet{grid-row:1/3}.framebar{padding:6px 9px}.line{gap:6px 10px}
}
@media(max-width:430px){
header .line{gap:7px}header{padding:9px 10px}header button{padding:6px 9px}
.segment{gap:8px}.segment button{font-size:13px}#brand svg{display:none}
.filters>input,.filters>select{font-size:16px}.filters .line{gap:4px}
}
@media print{
#shell,#work,#desk,#sheet{height:auto;display:block;overflow:visible}
header,aside,button,select,#picked{display:none!important}
.frame,.frame img{max-height:320px}
.split{grid-template-columns:1fr 1fr}
.section{break-inside:avoid}
}
</style>

</head><body>
<div id="shell">
<header>
<div id="brand">
<svg viewBox="0 0 40 40" width="38" height="38" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">
<circle cx="20" cy="20" r="18"/><circle cx="20" cy="20" r="12.5"/>
<path d="M4 20h8M20 4v8M28 20h8M20 28v8M15 20h10M20 15v10"/></svg>
<div><h1>图版核对</h1><small>从 80ED 到 180SAW　·　折射镜篇二稿</small></div>
</div>
<div class="line"><a id="reader" target="_blank" rel="noreferrer">二稿对读 ↗</a><button id="basket">撤图预演</button></div>
</header>
<div id="work">
<aside id="side" aria-label="图版目录">
<div class="filters">
<input id="query" type="search" autocomplete="off" placeholder="搜图号、机型、作者或定位" aria-label="搜索图版">
<select id="scope" aria-label="筛选待核项目"></select>
<select id="group" aria-label="筛选查证对象"><option value="">全部查证对象</option></select>
<div class="line between"><small id="count" aria-live="polite"></small><button class="textbtn" id="reset">清除筛选</button></div>
</div>
<div id="results"></div>
</aside>
<main id="desk" aria-label="单幅核对"><div class="wrap" id="article"></div></main>
<main id="sheet" hidden style="grid-column:1/-1" aria-label="撤图预演">
<div class="wrap">
<div class="headrow line between">
<h2 tabindex="-1" id="sheettitle">撤图预演</h2>
<div class="line"><button id="return">返回图版</button><button class="primary" id="export">导出文字清单</button></div>
</div>
<p class="explain">选中表示模拟撤下。整幅撤下时联查图注、图源、图内文字和相关正文。分幅须分别查证，保留任何部分都须另核授权。预演不写回二稿，刷新后清空选择。</p>
<div class="line"><button id="addpage"></button><button id="addall">选全部 110 处</button><button id="clear">清空预演</button></div>
<div id="totals" aria-live="polite" class="facts"></div>
<div id="picked" class="line"></div><div id="report"></div>
</div>
</main>
</div></div>
<script type="application/json" id="records">@@DATA@@</script>
<script>
'use strict';
const data=JSON.parse(document.getElementById('records').textContent);
const {rows,refs,plans,terms}=data;
const el=id=>document.getElementById(id);
const create=(tag,cls='',txt='')=>{
  const e=document.createElement(tag);
  if(cls)e.className=cls;
  if(txt!=='')e.textContent=txt;
  return e;
};
const div=cls=>create('div',cls);
const para=(s,cls='')=>create('p',cls,s);
const title=s=>create('h3','',s);
const button=(name,fn,cls='')=>{
  const btn=create('button',cls,name);
  btn.onclick=fn;
  return btn;
};
function link(label,url){
  const a=create('a','',label+' ↗');
  a.href=url;
  a.target='_blank';
  a.rel='noreferrer noopener';
  return a;
}
function resources(entries){
  const wrap=div('resources line');
  for(const [label,url] of entries)if(url)wrap.append(link(label,url));
  return wrap;
}
function expand(label,...children){
  const d=create('details');
  d.append(create('summary','',label),...children);
  return d;
}
function toggle(node,state){node.setAttribute('aria-pressed',String(state));return node}
const nameOf=f=>f==='封面'?f:'图 '+f;
const ordered=items=>Array.from(new Set(items.filter(Boolean))).sort();
const pdf=p=>data.pdf+'#page='+p;
const changed=r=>refs[r.loc].original!==refs[r.loc].reading;
const flags={
  all:['全部图版',()=>true],
  boxes:['可核分幅位置',r=>r.parts.some(p=>p.box.length)],
  fix:['图源链接待修',r=>!['单址','另核封面'].includes(r.status)],
  written:['另核书面许可',r=>!!r.warning],
  charts:['图内读数',r=>!!r.chart.range],
  correct:['图注优先复看',r=>r.captions[0]?.issue==='纠正'],
  whole:['留图另有备选',r=>!!r.captions.length],
  one:['只留一侧备选',r=>r.captions.length>1],
  edits:['图注已有试读',changed],
  plans:['正文有撤图备选',r=>!!r.ids.length],
  versions:['另有图像版本',r=>!!r.version]
};
const index=rows.map(r=>[
  nameOf(r.f),r.file,r.batch,r.archive,r.loc,r.credit,r.by,r.title,refs[r.loc].original,
  refs[r.loc].reading,r.caution,r.keep,...r.links,...r.ids,...r.trial,...r.groups,
  ...r.captions.flatMap(c=>[c.id,c.text,c.basis]),...r.parts.flatMap(p=>[p.note,p.ref,terms[p.code].name]),r.chart.range
].join(' ').toLowerCase());
let current=10,tab=0,part=-1,subset=rows;
const omitted=new Set();
function filter(){
  const value=el('query').value.trim().toLowerCase(), group=el('group').value;
  const number=/^(图\s*)?0*\d+$/.test(value)?Number(value.replace(/^图\s*/,'')):null;
  const match=flags[el('scope').value][1];
  return rows.filter(r=>match(r)&&(!group||r.groups.includes(group))&&
    (number!==null?number===r.number:index[r.number].includes(value)));
}
function updateButtons(){
  el('basket').textContent=el('sheet').hidden?'撤图预演 · '+omitted.size:'返回图版';
  const b=el('omit');
  if(b){
    const active=omitted.has(rows[current].f);
    toggle(b,active).textContent=active?'已选撤下 · 取消':'模拟撤下';
  }
  for(const pick of el('results').querySelectorAll('button')){
    const r=rows[Number(pick.value)], active=omitted.has(r.f);
    pick.setAttribute('aria-current',String(r.number===current));
    pick.classList.toggle('omitted',active);
    pick.querySelector('b').textContent=nameOf(r.f)+(active?' · 撤':'');
  }
}
function buildList(){
  const list=el('results');
  list.replaceChildren();
  el('count').textContent=subset.length+' / 110 处';
  if(!subset.length)list.append(para('没有符合条件的图版。','empty'));
  for(const r of subset){
    const pick=button('',()=>select(r.number),'pick');
    pick.value=r.number;
    const img=create('img','thumb');
    img.alt='';
    img.loading='lazy';
    img.src=r.img;
    const entry=create('span','entry'),head=create('span','locator');
    head.append(create('b'),create('span','','第 '+r.page+' 页'));
    entry.append(head,create('span','snip',refs[r.loc].original.replace(/^图\s*\d+\s*/,'')));
    pick.append(img,entry);
    list.append(pick);
  }
}
function select(n,remember=true){
  const r=rows[n];
  if(!r)return;
  current=n;
  part=-1;
  tab=0;
  if(remember){
    try{history.replaceState(null,'','#fig-'+n)}
    catch(e){if(e.name!=='SecurityError')throw e}
  }
  el('desk').scrollTop=0;
  draw(r);
  updateButtons();
  el('results').querySelector('[aria-current=true]')?.scrollIntoView({block:'nearest',inline:'nearest'});
}
function refresh(tryN=current){
  subset=filter();
  buildList();
  if(subset.length)select(subset.includes(rows[tryN])?tryN:subset[0].number);
  else el('article').replaceChildren(para('试试清除筛选，或只输入一个图号。','empty'));
}
function reset(group='',n=current){
  el('query').value='';
  el('scope').value='all';
  el('group').value=group;
  refresh(n);
}
function jump(){
  const i=location.hash.match(/^#fig-(\d{1,3})$/);
  if(i&&rows[Number(i[1])]){
    showSheet(false);
    reset('',Number(i[1]));
  }else refresh();
}
function bounds(r){
  const area=el('bounds');
  area.replaceChildren();
  if(part<0)return;
  if(r.number===87){
    for(const [s,k,,l,end] of data.marks.filter(m=>m[0]==='刻度0微米')){
      const line=div('guide'+(k==='格线'?'':' word'));
      line.style.left=(100*(l+end)/2/r.dims[0])+'%';
      area.append(line);
    }
  }else if(r.parts[part]?.box.length){
    const [x,y,right,bottom]=r.parts[part].box,[w,h]=r.dims;
    const rect=div('rect');
    Object.assign(rect.style,{left:100*x/w+'%',top:100*y/h+'%',width:100*(right-x)/w+'%',height:100*(bottom-y)/h+'%'});
    area.append(rect);
  }
}
function stage(r){
  const target=create('figure','stage'),paper=div('paper'),frame=div('frame');
  const [w,h]=r.dims, img=create('img'), area=div('bounds');
  frame.style.width='min(100%, '+(46*w/h)+'vh)';
  frame.style.aspectRatio=w+' / '+h;
  area.id='bounds';
  img.alt=refs[r.loc].original;
  img.onerror=()=>{
    frame.classList.add('error');
    img.hidden=area.hidden=true;
    frame.append(para('未能读取图库文件。请确认本机有原件，在当前检出目录重新生成两页。','warn'));
  };
  img.src=r.img;
  frame.append(img,area);
  paper.append(frame);
  const bar=div('framebar'),caption=create('figcaption','caption');
  bar.append(create('span','',(r.archive||r.file)+'　'+r.size+'　·　'+r.proof),link('图库原件',r.img));
  caption.append(create('div','caplabel','二稿原文'),para(refs[r.loc].original));
  target.append(paper,bar,caption);
  return target;
}

function circleDemo(root){
  const draw=div('drawing'), controls=div(''),output=para('','facts');
  const svg=(tag,attrs)=>{
    const e=document.createElementNS('http://www.w3.org/2000/svg',tag);
    for(const [name,v] of Object.entries(attrs))e.setAttribute(name,v);
    return e;
  };
  const view=svg('svg',{viewBox:'-32 -32 64 64',role:'img','aria-label':'像圈与矩形的几何关系'});
  const ring=svg('circle',{cx:0,cy:0,fill:'#f1f5ec',stroke:'#65978a','stroke-width':.45});
  const box=svg('rect',{fill:'#267a6824',stroke:'#12594b','stroke-width':.45});
  const ray=svg('path',{stroke:'#b16328','stroke-width':.45});
  view.append(ring,box,ray,svg('circle',{r:.6,cx:0,cy:0,fill:'#873f12'}));
  const cases=[[36,24,45],[44,33,55]];
  const mode=create('select'),offset=create('input');
  mode.setAttribute('aria-label','画幅和像圈直径');
  cases.forEach(([w,h,d],i)=>mode.add(new Option(w+' × '+h+' mm，直径 '+d+' mm',i)));
  offset.type='range';offset.min=-5;offset.max=5;offset.step=.1;offset.value=0;
  offset.setAttribute('aria-label','水平偏移毫米数');
  function calculate(){
    const [w,h,d]=cases[Number(mode.value)],x=Number(offset.value);
    const margin=d/2-Math.hypot(w/2+Math.abs(x),h/2);
    ring.setAttribute('r',d/2);
    for(const [k,v] of Object.entries({x:x-w/2,y:-h/2,width:w,height:h}))box.setAttribute(k,v);
    box.setAttribute('stroke',margin<0?'#b04831':'#12594b');
    ray.setAttribute('d','M0 0L'+(x+(x<0?-1:1)*w/2)+' '+(-h/2));
    output.textContent='水平偏移 '+x.toFixed(1)+' mm，最远角点'+(margin<0?'超出 ':'余量 ')+Math.abs(margin).toFixed(3)+' mm。';
  }
  mode.onchange=offset.oninput=calculate;
  controls.append(mode,para('水平偏移（−5 至 +5 mm）','quiet'),offset,output,
    button('恢复同心',()=>{offset.value=0;calculate()},'slim'));
  draw.append(view,controls);
  calculate();
  root.append(title('矩形四角与名义像圈'),draw,para('只演示圆与矩形的几何关系。画幅边角的照度还须实测。','quiet'));
}
function inspectChart(r,root){
  const c=r.chart;
  root.append(title('读图范围'),para(c.range),para(c.advice),para(c.basis,'quiet'),
    resources([['本地复核材料',c.proof],...c.refs]));
  if(r.number===87){
    const mark=button('',()=>{part=part<0?0:-1;update()});
    function update(){
      toggle(mark,part>=0).textContent=part<0?'在原图标出两个中心':'隐藏中心线';
      bounds(r);
    }
    const list=div('section');
    for(const [s,k,v,l,end] of data.marks){
      list.append(para(s+'　'+k+'　'+v+' μm　·　横坐标 '+((l+end-1)/2)+' px','mono'));
    }
    root.append(para('按像素中心计，金线为零格线 877，红线为零字 854.5，后者偏左 22.5 像素。','explain'),
      mark,expand('核查 8 个数据点和 5 组刻度',list));
    update();
  }
  if(r.number===96)circleDemo(root);
}
function inspectParts(r,root){
  const controls=div('line'), block=div('section');
  const picks=[['整幅',-1],...r.parts.map((p,i)=>[p.side+(p.pending?' · 待查':''),i])];
  for(const [name,i] of picks){
    const btn=button(name,()=>{part=i;update()},'partbtn');
    if(i>=0)btn.title=r.parts[i].note;
    controls.append(btn);
  }
  function update(){
    Array.from(controls.children).forEach((b,i)=>toggle(b,part===i-1));
    block.replaceChildren();
    bounds(r);
    const sources=part<0?r.parts:[r.parts[part]];
    for(const p of sources){
      const info=div('section'),head=div('line between');
      head.append(title(p.side+'　'+p.note),create('span','figurecode',p.code+' · '+p.ref));
      info.append(head);
      if(p.box.length){
        info.append(para('图库像素框 ['+p.box.join(', ')+']　·　灰度相关 '+p.score,'quiet'));
      }else if(p.pending)info.append(para('尚未对到同一画面。所列链接只用于追查。','warn'));
      if(p.links.length)info.append(resources(p.links));
      if(p.sha)info.append(expand('对照件 SHA-256',para(p.sha,'mono')));
      block.append(info);
    }
  }
  if(r.parts.some(p=>p.box.length)||r.parts.length>1)root.append(controls);
  root.append(block);
  update();
}
function credit(r,root){
  const panel=div('section');
  panel.append(title('图源与署名　·　'+r.status));
  if(r.credit){
    panel.append(para(refs[r.credit].original),locBar(r.credit));
  }else panel.append(para('封面与图 07 使用同一图库文件，分别核对使用范围。'));
  panel.append(para('署名线索　'+r.by,'quiet'));
  r.fix.forEach(s=>panel.append(para(s,'warn')));
  if(r.urls.length)panel.append(resources(r.urls.map((u,i)=>['出处 '+(i+1),u])));
  const facts=[para(r.file+'　'+r.sha,'mono'),para('图库与二稿嵌图　'+r.proof+(r.delta?'　·　RGB 均差 '+r.delta:''))];
  if(r.version)facts.push(para(r.version,'warn'));
  panel.append(expand('原件指纹与版本',...facts));
  root.append(panel);
}
function useTerms(r,root){
  root.append(para('所有图版均待核。找到出处、匹配画面或在网上可以浏览，都不能代替出版许可。','advice'));
  if(r.warning)root.append(para('另核书面许可　'+r.warning.replaceAll('|','、'),'warn'));
  if(r.chart.range){
    root.append(para('如需重绘，保留来源键、量纲和比较范围，另核原始数据与制图授权。','explain'));
    inspectChart(r,root);
  }
  for(const k of r.groups){
    const g=terms[k],section=div('section'), head=div('line between');
    const sides=r.parts.filter(p=>p.code===k).map(p=>p.side).join('、');
    const count=rows.filter(obj=>obj.groups.includes(k)).length;
    head.append(title(sides+'　·　'+g.name),button('查看同组 '+count+' 处',()=>reset(k),'slim'));
    section.append(head,para(k+'　'+g.kind+'　·　共 '+g.count+' 项　·　'+g.basis,'quiet'),
      para(g.terms),para(g.next,'facts'),resources(g.links));
    root.append(section);
  }
  root.append(title('整幅撤下时仍要交代'),para(r.keep));
}
function locBar(loc){
  const rec=refs[loc],bar=div('line resources');
  bar.append(create('span','mono',loc),link('二稿第 '+rec.page+' 页',pdf(rec.page)));
  if(rec.linked)bar.append(link('对读此处',data.reader+'#'+loc));
  return bar;
}
function variant(p,set){
  const hits=p.figs.filter(f=>set.has(f));
  if(!hits.length)return null;
  const phrase=hits.length===p.figs.length?p.all:p.single[hits[0]];
  return {hits,phrase,text:p.before+phrase+p.after,kept:p.figs.filter(f=>!set.has(f))};
}
function compare(left,right,first='二稿',second='试读',before='',after=''){
  const box=div('split');
  for(const [s,cls,name] of [[left,'reference',first],[right,'proposed',second]]){
    const card=div(cls);
    card.append(create('strong','',name),before,create('mark','',s),after);
    box.append(card);
  }
  return box;
}
function optionCard(id,set){
  const p=plans[id],v=variant(p,set),section=div('section');
  if(!v)return section;
  section.append(title(id+'　撤下 '+v.hits.map(nameOf).join('、')+
    (v.kept.length?'　保留 '+v.kept.map(nameOf).join('、'):'')),locBar(p.loc),
    compare(p.old,v.phrase,p.active?'现有试读 · '+p.active:'现有文字','撤图备选',p.before,p.after),para(p.why,'quiet'));
  return section;
}
function reading(r,root){
  const proposed=new Set([...omitted,r.f]);
  root.append(title('核对图文关系'),para('撤图时保留　'+r.keep,'explain'));
  if(r.ids.length){
    root.append(para(omitted.has(r.f)?'以下按当前撤图选择预演。':'以下假设再撤下本图。预演清单尚未选中本图。','advice'));
    for(const id of r.ids)root.append(optionCard(id,proposed));
  }
  const group=ordered([r.loc,...r.links,...r.inside]);
  for(const loc of group){
    const ref=refs[loc],row=div('section');
    row.append(title(ref.kind+(loc===r.loc?' · 本图':'')),locBar(loc));
    if(ref.original===ref.reading)row.append(para(ref.original));
    else row.append(compare(ref.original,ref.reading));
    root.append(row);
  }
  root.append(para('试读和备选均待编辑确认。其余关联见各定位的对读条目。','explain'));
}
function captionChoices(r,root){
  const hasCut=r.captions.length>1;
  root.append(para(omitted.has(r.f)?'撤图清单已选本图。以下仅供比较保留图片的另一种处理，不会带入本次撤图清单。':
    '按选片范围比较原图注和备选。图文未写回，许可、署名和版式仍须另核。','explain'));
  const choices=div('line'),detail=div('section');
  function pick(i){
    const c=r.captions[i];
    part=c.scope==='整幅'?-1:r.parts.findIndex(p=>p.side===c.scope[2]);
    bounds(r);
    Array.from(choices.children).forEach((b,j)=>toggle(b,i===j));
    detail.replaceChildren();
    detail.append(compare(refs[r.loc].original,c.text,'二稿 · '+r.loc,'备选 · '+c.scope+' · '+c.issue),
      para(c.note,'facts'),resources([[c.id+'　'+c.basis,c.proof]]));
    if(c.sources.length)detail.append(para('保留范围　'+c.sources.join('　'),'quiet'));
    if(r.credit){
      detail.append(para('二稿原署名　'+refs[r.credit].original),locBar(r.credit));
    }
  }
  if(hasCut){
    for(const [i,c] of r.captions.entries())choices.append(button(c.scope,()=>pick(i),'partbtn'));
    root.append(choices);
  }
  root.append(detail);
  pick(0);
}
function draw(r){
  const page=el('article'),header=div('line between headrow'),nav=div('jump');
  const info=div('line tool'),where=subset.indexOf(r);
  for(const [d,label] of [[-1,'上一幅'],[1,'下一幅']]){
    const next=subset[where+d];
    const b=button(d<0?'‹':'›',()=>select(next.number));
    b.setAttribute('aria-label',label);
    b.disabled=!next;
    nav.append(b);
  }
  header.append(create('h2','',nameOf(r.f)+'　·　第 '+r.page+' 页'),nav);
  const omit=button('',()=>{
    if(omitted.has(r.f))omitted.delete(r.f);
    else omitted.add(r.f);
    updateButtons();
    if(tab===1||tab===3)changeTab(tab);
  },'slim');
  omit.id='omit';
  info.append(create('span','quiet',r.title),link('翻到二稿',pdf(r.page)),omit);
  const note=div('advice'),segment=div('segment'),content=div('');
  note.append(create('b','','核对要点'),r.caution);
  const labels=[r.chart.range?'图内读数':'分幅与出处','正文联读','使用条件'];
  if(r.captions.length)labels.push('留图备选');
  function changeTab(i){
    if(tab!==i)part=-1;
    tab=i;
    Array.from(segment.children).forEach((btn,j)=>toggle(btn,i===j));
    content.replaceChildren();
    bounds(r);
    if(i===0){
      if(r.chart.range)inspectChart(r,content);
      else inspectParts(r,content);
      credit(r,content);
    }else if(i===1)reading(r,content);
    else if(i===2)useTerms(r,content);
    else captionChoices(r,content);
  }
  labels.forEach((label,i)=>segment.append(button(label,()=>changeTab(i))));
  page.replaceChildren(header,info,stage(r),note,segment,content);
  changeTab(tab);
}

function scenario(){
  const selected=rows.filter(r=>omitted.has(r.f));
  const muted=ordered(selected.flatMap(r=>[r.loc,r.credit,...r.inside]));
  const edits=Object.keys(plans).filter(k=>variant(plans[k],omitted));
  return {selected,muted,edits};
}
const rule='预演未采用。仍须核图号、交叉引用、图权和实际排版。';
function recap(s){
  return '模拟撤下 '+s.selected.length+' 处。复看图注、图源及图内文字 '+s.muted.length+' 处，正文备选 '+s.edits.length+' 处。';
}
function listText(){
  const s=scenario();
  const lines=['折射镜篇二稿 · 撤图预演',recap(s),rule,'','逐图保留要点'];
  for(const r of s.selected){
    lines.push(nameOf(r.f)+'　'+r.loc+'　'+r.keep,
      '复看　'+[r.loc,r.credit,...r.inside].filter(Boolean).join(' '));
  }
  lines.push('','正文对照');
  for(const id of s.edits){
    const p=plans[id],v=variant(p,omitted);
    lines.push('',id+'　'+p.loc+'　撤下 '+v.hits.map(nameOf).join('、')+
      '　仍留 '+(v.kept.map(nameOf).join('、')||'无'),
      '现有　'+refs[p.loc].reading,'备选　'+v.text,'核对　'+p.why);
  }
  return lines.join('\r\n');
}
function report(){
  const s=scenario(),chips=el('picked'),body=el('report');
  chips.replaceChildren();
  body.replaceChildren();
  el('addpage').textContent='加入筛选结果 '+subset.length+' 处';
  el('addpage').disabled=!subset.length;
  el('totals').textContent=recap(s);
  el('export').disabled=el('clear').disabled=!s.selected.length;
  if(!s.selected.length){
    body.append(para('可在图版中选择“模拟撤下”，也可一次加入筛选结果。','empty'));
    return;
  }
  for(const r of s.selected){
    const chip=button(nameOf(r.f)+' ×',()=>{omitted.delete(r.f);report()});
    chip.setAttribute('aria-label','取消撤下'+nameOf(r.f));
    chips.append(chip);
  }
  body.append(para(rule,'advice'));
  const keep=div('section');
  for(const r of s.selected){
    const item=div('line');
    item.append(button(nameOf(r.f),()=>{showSheet(false);reset('',r.number)},'slim'),r.keep);
    keep.append(item,para([r.loc,r.credit,...r.inside].filter(Boolean).join('　'),'mono quiet'));
  }
  body.append(expand('逐图保留要点与定位（'+s.selected.length+'）',keep));
  for(const k of s.edits)body.append(optionCard(k,omitted));
  if(!s.edits.length)body.append(para('当前选择没有配套正文替换句。仍需逐图核对。','explain'));
}
function showSheet(open){
  const wasOpen=!el('sheet').hidden;
  el('sheet').hidden=!open;
  el('side').hidden=el('desk').hidden=open;
  if(open){
    report();
    el('sheet').scrollTop=0;
    el('sheettitle').focus();
  }else if(wasOpen){
    if(subset.length)draw(rows[current]);
    el('basket').focus();
  }
  updateButtons();
}
for(const [key,[name,f]] of Object.entries(flags)){
  el('scope').add(new Option(name+' · '+rows.filter(f).length,key));
}
for(const [k,g] of Object.entries(terms))el('group').add(new Option(k+' · '+g.name,k));
el('reader').href=data.reader;
el('query').oninput=el('scope').onchange=el('group').onchange=()=>refresh();
el('reset').onclick=()=>reset();
el('basket').onclick=()=>showSheet(el('sheet').hidden);
el('return').onclick=()=>showSheet(false);
el('addpage').onclick=()=>{subset.forEach(r=>omitted.add(r.f));report()};
el('addall').onclick=()=>{rows.forEach(r=>omitted.add(r.f));report()};
el('clear').onclick=()=>{omitted.clear();report()};
el('export').onclick=()=>{
  const blob=new Blob(['\ufeff',listText()],{type:'text/plain;charset=utf-8'});
  const temp=URL.createObjectURL(blob);
  const a=create('a');
  a.download='二稿撤图预演.txt';a.href=temp;
  document.body.append(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(temp),2000);
};
window.addEventListener('hashchange',jump);
window.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&!el('sheet').hidden)showSheet(false);
});
jump();
</script></body></html>
"""
