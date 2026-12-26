"""Static, local-only reader for check_reader.py. No third-party assets or network requests."""

TEMPLATE = r"""<!doctype html>
<html lang="zh-Hans"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>二稿对读 · 从 80ED 到 180SAW</title>
<style>
:root{--ink:#1c332f;--muted:#536863;--paper:#fafbf7;--line:#d9e1db;--teal:#086456;--green:#e4f2ea;
--rust:#8d4428;--warm:#f8f0e3;--type:"Source Han Serif SC","Noto Serif CJK SC","Songti SC","SimSun",serif;
--mono:Consolas,"SFMono-Regular",monospace;--wash:#f1f5f1;--night:#133c35}
*{box-sizing:border-box}
body{margin:0;color:var(--ink);background:var(--paper);font:15px/1.6 "Microsoft YaHei UI","PingFang SC",sans-serif;
text-rendering:optimizeLegibility}
button,input,select{font:inherit;color:inherit}button,select,summary{cursor:pointer}
button{background:white;border:1px solid var(--line);border-radius:6px;padding:6px 12px}button:disabled{opacity:.42;cursor:default}
button:not(:disabled):hover{color:var(--teal);border-color:#96b6a9;background:#f0f7f3}
a{color:var(--teal);text-decoration-thickness:1px;text-decoration-color:#88b9ac;text-underline-offset:4px;overflow-wrap:anywhere}
button:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible,a:focus-visible{outline:3px solid #ce8240;outline-offset:2px}
[hidden]{display:none!important}h1,h2,h3,p{margin:0}small{font-size:13px;color:var(--muted)}
.shell{height:100dvh;display:grid;grid-template-rows:auto 1fr}
header{display:flex;align-items:center;justify-content:space-between;gap:18px;padding:15px 27px;background:var(--night);color:#fff}
.brand{display:flex;align-items:center;gap:14px}
.orbit{display:block;color:#f6cd8c;width:38px;height:38px;flex:none}
h1{font:600 22px/1.3 var(--type);letter-spacing:.04em}
.subtitle{font-size:12px;letter-spacing:.14em;color:#bee0d5;margin-top:3px}
.notice{font-size:13px;color:#d6eae1;text-align:right}
.notice b{color:#ffdaab;font-size:14px;letter-spacing:.04em;display:block}
header a{color:white;text-decoration-color:#b4ddce}
.layout{display:grid;grid-template-columns:clamp(285px,25vw,384px) minmax(0,1fr);min-height:0}
aside{display:flex;flex-direction:column;min-height:0;border-right:1px solid var(--line);background:white}
.search{padding:18px 16px 11px;border-bottom:1px solid var(--line)}
#q,select{width:100%;background:white;border:1px solid #b3c6bc;border-radius:6px;padding:9px;font-size:14px}
#q{font-size:15px;background:#f7faf8;margin-bottom:9px}
.scopes{display:grid;grid-template-columns:1fr 84px;gap:7px}
.scopes select{padding:6px 3px}
.meta,.top,.tools,.tags{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.meta,.top{justify-content:space-between}.meta{margin-top:12px;font-size:13px;color:var(--muted)}
.bare{color:var(--teal);padding:2px 5px;border:0;background:none}
#items{overflow:auto;overscroll-behavior:contain;padding:6px;min-height:0}
.pick{width:100%;text-align:left;display:block;line-height:1.55;padding:10px 12px;border:1px solid transparent;border-bottom-color:#edf0ed;
border-left:3px solid transparent;border-radius:3px}
.pick[aria-current=true]{background:var(--green);border-left-color:var(--teal)}
.pick[aria-current=true] .snip{color:var(--ink)}
.ref{font:600 14px/1.5 var(--mono);color:var(--teal)}
.snip{font-size:14px;color:#40534d;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden;
overflow-wrap:anywhere;margin-top:3px}
.cap{font-size:12px;color:var(--muted);font-weight:400}.cap.warn{color:var(--rust);font-weight:600}
main{overflow:auto;min-height:0;scrollbar-gutter:stable}
.wrap{max-width:1180px;margin:auto;padding:20px clamp(20px,3vw,47px) 52px}
.top{font-size:13px;color:var(--muted);margin-bottom:15px}.tools{gap:6px}
.eyebrow{font:600 14px var(--mono);color:var(--teal);letter-spacing:.04em}
h2{font:600 clamp(23px,2vw,28px)/1.4 var(--type);margin:7px 0 9px;overflow-wrap:anywhere}
.tags{gap:6px;margin-bottom:18px}.tag{line-height:1.9;font-size:13px;color:var(--teal);background:var(--green);
padding:0 8px;border-radius:4px;overflow-wrap:anywhere}.tag.hot{color:var(--rust);background:#f9e6d4}
.advice{background:var(--warm);border-left:3px solid #bd7846;padding:13px 17px;margin-bottom:18px}
.advice h3{font-size:16px;color:#783e22;margin:0 0 4px}.advice p{font-size:14px;line-height:1.78}
.advice a{font-size:13px;display:inline-block;margin-top:4px}
.compare{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.compare.single{grid-template-columns:1fr}
.panel{border:1px solid var(--line);border-radius:7px;background:#fff;overflow:hidden;min-width:0}
.panel h3{font-size:14px;font-weight:600;background:#f2f3ee;padding:9px 16px;display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap}
.panel.alt h3{background:#e3f1e9;color:#075344}
.panel p{padding:14px 16px 17px;font-size:16px;line-height:1.92;white-space:pre-wrap;overflow-wrap:anywhere;letter-spacing:.01em}
.del{color:#79391e;background:#fce6d8}.ins{background:#cdf0da;color:#134a38}
.clean .del,.clean .ins{color:inherit;background:transparent}
.changekey{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:8px 0 15px;color:var(--muted);font-size:13px;
flex-wrap:wrap}.changekey label{display:flex;align-items:center;gap:4px;cursor:pointer}input{accent-color:var(--teal)}
.note{display:grid;grid-template-columns:5em 1fr;gap:8px;font-size:14px;margin:8px 0;line-height:1.78}.note b{color:var(--teal)}
.jump{display:flex;flex-wrap:wrap;gap:8px;margin:9px 0 16px}.jump button{font-size:13px;padding:4px 9px}
details{border-top:1px solid var(--line);margin:0}summary{padding:14px 3px;color:#133c35;font-weight:600;font-size:16px}
summary::marker{color:#49766b}summary small{margin-left:10px;font-weight:400}
.noteitem{padding:0 12px 15px 21px;overflow-wrap:anywhere;line-height:1.74}.noteitem b{font-size:14px}.noteitem p{font-size:14px;color:#3a514b;
margin-top:5px;white-space:pre-wrap}.noteitem+.noteitem{border-top:1px dotted #d9e2df;padding-top:13px}
.resources{margin:15px 0 4px}.links{display:flex;gap:5px 16px;flex-wrap:wrap;padding-bottom:12px;font-size:14px}
.end{border-top:1px solid var(--line);margin-top:18px;padding:12px 0 0;color:var(--muted);font-size:13px;line-height:1.85}
.end a{margin-right:14px}.empty{max-width:540px;margin:13vh auto;padding:20px}.empty p{margin-bottom:20px}
@media(max-width:1050px){.panel p{font-size:15px;padding:12px}.wrap{padding:17px}.compare{gap:9px}}
@media(max-width:900px){.compare{grid-template-columns:1fr}h1{font-size:19px}.notice{font-size:12px}.layout{grid-template-columns:262px minmax(0,1fr)}}
@media(max-width:710px){.shell{display:block;height:auto}.layout{display:block}header{padding:13px 15px}.orbit,.notice span{display:none}
h1{font-size:17px}.subtitle{font-size:11px}.notice b{font-size:12px}.search{padding:12px 15px 7px}.meta{margin-top:7px}
#items{max-height:155px;border-bottom:1px solid var(--line)}.pick{padding:5px 10px}.snip{-webkit-line-clamp:1;font-size:13px}
main{overflow:visible}.wrap{padding:15px}.note{grid-template-columns:1fr;gap:3px}.tools button{padding:5px 9px}.top{margin-bottom:8px}
h2{font-size:21px}.tags{margin-bottom:12px}.scopes{grid-template-columns:1fr 110px}}
@media print{aside,.tools,.changekey,.jump,.orbit{display:none}.layout,.shell{display:block;height:auto}
header{background:white;color:var(--ink);padding:8px 0}.notice b,.subtitle{color:var(--ink)}
main{overflow:visible}.wrap{padding:5px}.noteitem,.panel,.advice{break-inside:avoid}details{break-before:auto}}
</style></head>
<body><div class="shell">
<header><div class="brand">
<svg class="orbit" aria-hidden="true" viewBox="0 0 42 42" fill="none" stroke="currentColor" stroke-width="1.3"><circle cx="21" cy="21" r="17"/><circle cx="21" cy="21" r="11" stroke-dasharray="22 4 21 5"/><circle cx="21" cy="21" r="3" fill="currentColor"/><path d="M2 21h12m14 0h12M21 2v12m0 14v12"/></svg>
<div><h1>从 80ED 到 180SAW</h1><div class="subtitle">折射镜篇　／　二稿对读</div></div></div>
<div class="notice"><b>供审阅 · 未写回</b><span>逐段意见、编辑验收和出版许可分开记录</span></div></header>
<div class="layout"><aside aria-label="检索与定位"><div class="search">
<input type="search" id="q" aria-label="搜索定位、原文、编号或证据" placeholder="搜 80.10、REV-0022 或终止费" autocomplete="off">
<div class="scopes"><select id="scope" aria-label="范围"></select><select id="ch" aria-label="章节"><option value="">各章</option></select></div>
<div class="meta"><span id="total" role="status"></span><button class="bare" id="reset">重置</button></div>
</div><nav aria-label="匹配的段落" id="items"></nav></aside>
<main id="pane" aria-label="原文、试读及依据"><div class="wrap">
<div class="top"><span id="index"></span><div class="tools"><button id="prev">上一处</button><button id="next">下一处</button><button id="address">复制定位</button></div></div>
<article id="page"></article><noscript>请启用本地 JavaScript 以读取本文件中的记录。</noscript>
</div></main></div></div>
<script type="application/json" id="records">@@DATA@@</script>
<script>
"use strict";
const $=id=>document.getElementById(id)
const {records,aliases,sources,pdf}=JSON.parse($("records").textContent)
const byId=new Map(records.map(r=>[r.id,r]))
const opts=[
 ["core","未决与附录",r=>r.core],
 ["p1","P1 优先",r=>r.p1],
 ["edits","有试读",r=>r.active.length],
 ["cross","跨组核对",r=>r.cross],
 ["held","跨组保留",r=>r.reserved],
 ["issues","含问题号",r=>r.codes.length],
 ["links","多提案联读",r=>r.hint],
 ["cand","候选与续行",r=>r.candidate],
 ["missing","候选待补证",r=>r.candidate==="补证"],
 ["limit","证据有限",r=>r.limited],
 ["retired","已撤回",r=>r.withdraw],
 ["extra","另查复算与命题",r=>!r.core],
 ["all","全部定位",r=>true]
]
const norm=s=>String(s).normalize("NFKC").toLowerCase().trim()
const searchText=new Map(records.map(r=>[r.id,norm([r.id,r.key,r.title,r.chapter,r.kind,r.source,
  r.active,r.codes,r.keys,r.diff.map(t=>t[2]).join(""),r.p1?.slice(0,2),r.cross,r.candidate,
  r.blocks.flat().join(" "),r.hint].join(" "))]))
const menu=$("scope"), chapter=$("ch"), query=$("q"),list=$("items"),page=$("page")
let current="", matches=[], clean=false
function el(tag,cls="",s=""){
 const n=document.createElement(tag)
 if(cls)n.className=cls
 if(s)n.textContent=s
 return n
}
function a(text,href){
 const l=el("a","",text)
 if(!/^(https?:\/\/|file:\/\/\/)/i.test(href))return el("span","",text)
 l.href=href
 l.target="_blank"
 l.rel="noreferrer noopener"
 return l
}
function action(label,cls,fn){
 const b=el("button",cls,label)
 b.type="button"
 b.addEventListener("click",fn)
 return b
}
for(const [id,name,test] of opts)menu.add(new Option(name+" · "+records.filter(test).length,id))
for(const ch of [...new Set(records.map(r=>r.chapter))].sort())chapter.add(new Option(ch,ch))
function drawList(){
 const frag=document.createDocumentFragment()
 for(const r of matches){
  const b=action("","pick",()=>select(r.id,true,true))
  b.dataset.k=r.id
  const top=el("div","topline"), status=r.p1?"P1":r.withdraw?"撤回":r.candidate?"候选 · "+r.candidate:
    r.cross?"跨组":r.active.length?"试读":r.core?"未决":"复算与命题"
  top.append(el("span","ref",r.key),el("span","cap","　"+r.chapter+" · "+r.kind+"　"),
             el("span","cap"+(r.p1?" warn":""),status))
  b.append(top,el("span","snip",r.source.slice(0,130)))
  frag.append(b)
 }
 list.replaceChildren(frag)
 $("total").textContent=matches.length+" 处定位　·　按页码排列"
}
function search(prefer=""){
 const s=norm(query.value), test=opts.find(t=>t[0]===menu.value)[2]
 const exact=aliases[s.toUpperCase()]
 const words=s.split(/\s+/).filter(Boolean)
 matches=records.filter(r=>test(r)&&(!chapter.value||r.chapter===chapter.value)&&
   (!s||(exact ? r.id===exact : words.every(w=>searchText.get(r.id).includes(w)))))
 drawList()
 if(matches.length===0){
  current=""
  $("prev").disabled=$("next").disabled=$("address").disabled=true
  $("index").textContent="没有匹配的定位"
  const wrap=el("div","empty")
  wrap.append(el("p","","请检查关键词或放宽上方的章节与查阅范围。"),action("查看全部定位","",()=>reset("all")))
  page.replaceChildren(wrap)
  $("pane").scrollTop=0
  return
 }
 select(matches.some(r=>r.id===prefer)?prefer:matches[0].id)
}
function reset(scope="core",id="B2-P080-L010"){
 menu.value=scope
 chapter.value=""
 query.value=""
 search(id)
 if(current)updateHash(current)
}
function updateHash(id){
 if(location.hash.slice(1)!==id)location.hash=id
}
function select(id,commit=false,scroll=false){
 const i=matches.findIndex(r=>r.id===id)
 if(i<0)return
 current=id
 if(commit)updateHash(id)
 const selected=list.querySelector('[aria-current="true"]')
 if(selected)selected.removeAttribute("aria-current")
 const b=list.children[i]
 b.setAttribute("aria-current","true")
 const rect=b.getBoundingClientRect(), box=list.getBoundingClientRect()
 if(rect.top<box.top||rect.bottom>box.bottom)list.scrollTop+=rect.top-box.top-(list.clientHeight-b.offsetHeight)/2
 $("index").textContent="第 "+(i+1)+" / "+matches.length+" 处　·　"+matches[i].chapter+"　"+matches[i].kind
 $("prev").disabled=!i
 $("next").disabled=i===matches.length-1
 $("address").disabled=false
 $("address").textContent="复制定位"
 render(matches[i])
 $("pane").scrollTop=0
 if(scroll&&matchMedia("(max-width:710px)").matches)$("pane").scrollIntoView()
}
function jump(id){
 if(!byId.has(id))return
 if(!matches.some(r=>r.id===id)){
  query.value=""
  chapter.value=""
  menu.value=byId.get(id).core?"core":"all"
  search(id)
 }
 select(id,true,true)
}
function panel(r,side){
 const alt=side===2, box=el("section","panel"+(alt?" alt":""))
 const title=el("h3","",alt?"提议试读":"二稿原文")
 if(!alt)title.append(a("PDF 第 "+r.page+" 页 ↗",pdf+"#page="+r.page))
 else title.append(el("small","","未验收"))
 const p=el("p")
 if(!r.diff.length)p.textContent=r.source
 else for(const op of r.diff){
   if(!op[side])continue
   p.append(op[0]==="="?document.createTextNode(op[side]):el("span",alt?"ins":"del",op[side]))
 }
 box.append(title,p)
 return box
}
function note(label,s){
 const box=el("div","note")
 box.append(el("b","",label),el("span","",s))
 return box
}
function group(label,count,open=false){
 const d=el("details"), title=el("summary","",label)
 if(count)title.append(el("small","",String(count)))
 d.open=open
 d.append(title)
 return d
}
function render(r){
 const root=document.createDocumentFragment()
 root.append(el("div","eyebrow",r.id+"　/　"+r.key),el("h2","",r.title||r.kind))
 const tags=el("div","tags")
 for(const t of [r.p1?"P1":null,...r.codes,...r.active,r.candidate?"候选 · "+r.candidate:null,
                 r.withdraw?"撤回":null,r.cross?"跨组":null,r.limited?"证据有限":null,!r.core?"另查记录":null]){
   if(t)tags.append(el("span","tag"+(["P1","撤回","证据有限"].includes(t)?" hot":""),t))
 }
 root.append(tags)
 if(r.p1){
  const note=el("section","advice")
  note.append(el("h3","","待裁定　"+r.p1[0]),el("p","",r.p1[1]),a(r.p1[2]+" ↗",r.p1[3]))
  root.append(note)
 }
 const pair=el("div","compare"+(!r.diff.length?" single":"")+(clean?" clean":""))
 pair.append(panel(r,1))
 if(r.diff.length)pair.append(panel(r,2))
 root.append(pair)
 const legend=el("div","changekey")
 if(r.diff.length){
  const l=el("label")
  const box=el("input")
  box.type="checkbox";box.checked=!clean
  box.onchange=()=>{clean=!box.checked;pair.classList.toggle("clean",clean)}
  l.append(box,document.createTextNode("标示文字差异"))
  legend.append(l,el("span","","竖线与空栏的抽取差异，请对照 PDF。"))
 }else{
  legend.append(el("span","",r.withdraw?"旧提议已撤回。请按印本读原句。":"未列替换片段，仍需核对以下记录。"))
 }
 root.append(legend)
 if(r.hint)root.append(note("提案联读",r.hint))
 if(r.cross)root.append(note("跨组提示",r.cross))
 if(r.shape)root.append(note("栏位",r.shape))
 if(r.neighbors.length){
   const jumps=el("div","jump")
   for(const [dest,why] of r.neighbors){
     jumps.append(action(why+" · "+byId.get(dest).key+" →","",()=>jump(dest)))
   }
   root.append(jumps)
 }
 const g=new Map()
 for(const [kind,title,...text] of r.blocks){
  if(!g.has(kind))g.set(kind,[])
  const u=el("div","noteitem")
  u.append(el("b","",title))
  for(const s of text)u.append(el("p","",s))
  g.get(kind).push(u)
 }
 for(const type of ["跨组补核","逐段意见","候选复读","后补判断","提案","问题","证据限制","B、D 命题",
                    "A 组复算","目录","历史版本"]){
  if(!g.has(type))continue
  const open=["跨组补核","逐段意见","候选复读","后补判断"].includes(type)||type==="历史版本"&&r.withdraw||
        !g.has("逐段意见")&&type==="提案"||!r.core&&type==="B、D 命题"
  const d=group(type,g.get(type).length,open)
  d.append(...g.get(type))
  root.append(d)
 }
 if(r.links.length){
  const box=el("div","links resources")
  for(const [name,url] of r.links)box.append(a(name+" ↗",url))
  root.append(box)
 }
 if(r.keys.length){
   const d=group("按证据键回查",r.keys.length+" 个键",true)
   d.append(el("p","noteitem","同一键可能有多个原址。请用表名、行号和原件位置核对。点击外部来源才会联网。"))
   for(const k of r.keys){
    const item=el("div","noteitem")
    item.append(el("b","",k))
    if(Object.hasOwn(sources,k)){
      for(const [url,labels] of sources[k]){
        const p=el("p")
        p.append(a(labels.join(" · ")+" ↗",url),el("small","","　"+new URL(url).hostname))
        item.append(p)
      }
    }else item.append(el("span","cap","　按键查对应专项表或上方本地记录。"))
    d.append(item)
   }
   root.append(d)
 }
 const foot=el("div","end")
 foot.append(el("p","","本页按 S00 合行显示原文。编号的小数点前是 PDF 页，后是本页定位序号。"))
 foot.append(el("p","","515 处原索引、1 处联动附录及 2 处相邻正文之外，另列 122 处复算或命题。多处引用同一候选或复算时按原编号计一次。"))
 foot.append(el("p","","S-C 分派待确认。后补建议须经独立复核，书稿与图权仍待编辑处理。"))
 root.append(foot)
 page.replaceChildren(root)
}
function move(delta){
 const r=matches[matches.findIndex(r=>r.id===current)+delta]
 if(r)select(r.id,true)
}
$("prev").onclick=()=>move(-1)
$("next").onclick=()=>move(1)
$("reset").onclick=()=>reset()
$("address").onclick=async()=>{
 const id=current
 try{
   await navigator.clipboard.writeText(id)
   if(current===id)$("address").textContent="已复制"
 }catch{
   if(current!==id)return
   const range=document.createRange()
   range.selectNodeContents(page.querySelector(".eyebrow"))
   const selection=window.getSelection()
   selection.removeAllRanges()
   selection.addRange(range)
   $("address").textContent="请复制选中项"
 }
}
function fromHash(){
 const id=aliases[location.hash.slice(1).toUpperCase()]
 return byId.has(id)?id:""
}
query.oninput=()=>search()
menu.onchange=chapter.onchange=()=>search(current)
window.addEventListener("hashchange",()=>{
 const id=fromHash()
 if(id&&current!==id)jump(id)
})
const start=fromHash()||"B2-P080-L010"
menu.value=byId.get(start).core?"core":"all"
search(start)
</script></body></html>"""
