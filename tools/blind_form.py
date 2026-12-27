"""Build a standalone, network-free reading form with a neutral data block."""
import json


def render(spec):
    text = json.dumps(spec, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    escaped = text.replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026")
    return TEMPLATE.replace("@@ITEMS@@", escaped)


TEMPLATE = r"""<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>折射镜篇 · 独立审读</title>
<style>
:root{--ink:#172f38;--muted:#526775;--teal:#006453;--rule:#c8d6d5;--pale:#eef5f2}
*{box-sizing:border-box}
body{margin:0;background:#f5f5ef;color:var(--ink);font:16px/1.65 system-ui,"Microsoft YaHei",sans-serif}
main,header,footer{width:min(1180px,94%);margin:auto}
header,footer,.line{display:flex;flex-wrap:wrap;align-items:center;gap:.6rem}
header,footer{padding:18px 0}
header{border-bottom:1px solid var(--rule)}
h1{font-size:20px;letter-spacing:.06em;margin:0 auto 0 0}
h2{font-size:18px;margin:0}
b{font-weight:650}
button,a,summary{cursor:pointer}
button,input,select,textarea{font:inherit;color:inherit;background:white;border:1px solid #9eafaf;border-radius:6px;min-width:0;padding:.45em .75em;max-width:100%}
button{font-size:15px;font-weight:600}
button:hover,summary:hover{color:var(--teal);background:#e5f0ed}
button:disabled{opacity:.45;cursor:default}
.primary,a.primary{background:var(--teal);color:white;border-color:var(--teal)}
.primary:hover{background:#084e44;color:white}
:focus-visible{outline:3px solid #bd653b;outline-offset:3px}
small,footer,.minor{color:var(--muted);font-size:14px}
aside{display:flex;flex-wrap:wrap;justify-content:space-between;gap:.5rem;align-items:center;margin:16px 0}
nav{flex-wrap:wrap;display:flex;align-items:center;gap:.5rem}
select{font-size:15px}
#code{width:10.5em}
section{background:white;border:1px solid var(--rule);padding:clamp(16px,2.1vw,29px);border-radius:14px;min-width:0}
.grid{display:grid;grid-template-columns:1fr 1.1fr;align-items:start;gap:18px}
#location{font:600 15px/1.6 ui-monospace,Consolas,monospace;color:var(--teal)}
p{margin:.65em 0}
article{font:18px/1.95 Georgia,"Noto Serif CJK SC","SimSun",serif;overflow-wrap:anywhere;margin:20px 0}
a{color:var(--teal);text-underline-offset:.22em}
#source{display:inline-block;margin-left:auto;font-weight:600}
details{border-top:1px solid var(--rule);padding:10px 0}
summary{font-size:15px;font-weight:600;padding:.15em 0;color:var(--teal)}
details p,details div{overflow-wrap:anywhere;font-size:15px}
details div{padding:10px;background:var(--pale);margin-top:6px}
label.field{display:block;font-size:15px;font-weight:600;margin:.75rem 0 0}
textarea{display:block;width:100%;border:1px solid #a6b7b7;resize:vertical;padding:.55rem .7rem;margin-top:4px;line-height:1.55;font-size:16px;font-weight:400}
textarea::placeholder{color:#62747b}
#count{font-size:14px;font-weight:600}
progress{display:block;height:10px;width:100%;accent-color:var(--teal);margin-top:4px}
#msg,#stamp{overflow-wrap:anywhere}
#msg{background:#f4e9d4;border-left:4px solid #a25828;padding:.55rem 1rem}
#prev,#next{min-width:4.3rem}
footer{font-size:14px;align-items:start}
footer span{max-width:100%;overflow-wrap:anywhere}
.push{margin-left:auto}
[hidden]{display:none!important}
@media(max-width:830px){.grid{grid-template-columns:1fr}h1{width:100%}nav{width:100%}select{flex:1}#source{margin-left:0}}
@media(max-width:480px){button{font-size:14px;padding:.5em .6em}nav{gap:4px}select{max-width:calc(100% - 9.4rem)}article{font-size:17px}.push{margin-left:0}}
</style>
<header>
<h1>折射镜篇　<span id="kind">独立审读</span></h1>
<button id="load">载入草稿</button><input hidden type="file" accept=".json" id="file">
<button id="save">保存草稿</button><button id="lock" class="primary">锁定并导出</button>
</header>
<main>
<noscript>请在本机启用 JavaScript 以使用离线审读表。</noscript>
<aside>
<nav aria-label="阅览位置">
<button id="prev">上一处</button><select id="jump" aria-label="跳至指定位置"></select><button id="next">下一处</button>
</nav>
<div class="line"><div><div id="count"></div><progress id="bar" aria-label="已记录"></progress></div><button id="empty">找未填项</button></div>
</aside>
<p id="msg" role="status" hidden></p>
<div class="grid">
<section>
<div class="line"><b id="location"></b><a id="source" href="draft-2.pdf" target="_blank" rel="noopener noreferrer">打开原页 ↗</a></div>
<article id="reading"></article>
<details id="context"><summary>查看相邻两段</summary><div id="before"></div><div id="after"></div></details>
<details><summary>怎样记录和判级</summary>
<p>先看原页及上下文，连看图面与图注、表头与单位。自行查证来源，按对象、条件、量或因果环节拆分命题。多条命题在各栏用相同序号对应。若无独立命题，说明读到的内容和排除依据。</p>
<p>能够判定时，每条命题选一个主等级。P0 为明确物理或数学错误，P1 为机制或因果错误，P2 为缺必要条件，P3 为表述易误读，P4 为正确且适合科普深度。无法判定用 PX 并列明缺什么，如何补证。未审保留空白。</p>
<p>把实际读到的版本和位置与自己的推断分开。需要复算时保留输入、公式、单位和误差界。图面要说明核到的标记或区域。</p>
</details>
<details><summary>离线保存与交接</summary>
<p>解压后保持两份文件在同一目录。若阅读器未跳页，请按 PDF 的物理页码查找。此页不上传内容。关闭或刷新前请保存草稿，下次载入下载的 JSON 文件续填。</p>
<p>只填写分给自己的范围。锁定前填好复核代号及已填处的前三栏。锁定稿只读，保留原文件并将摘要另存给协调人。此后如需补正，另存新稿并说明缘由。时间取本机时钟。</p>
</details>
</section>
<section>
<div class="line"><h2>独立记录</h2><label class="minor push">复核代号 <input id="code" placeholder="锁定时填写" autocomplete="off"></label></div>
<label class="field">独立拆分<textarea rows="3" id="split" placeholder="逐条列出可独立查证的说法，注明原文位置"></textarea></label>
<label class="field">独立结论<textarea rows="3" id="conclusion" placeholder="对应各条写下判断、等级和适用条件"></textarea></label>
<label class="field">独立依据<textarea rows="4" id="basis" placeholder="原件、页码、读数或推导。资料不足时写明缺口"></textarea></label>
<label class="field">计算记录号或文件名 <small>如有</small><textarea rows="1" id="calc"></textarea></label>
<div class="line" style="margin-top:14px"><small id="state">请在离开前保存草稿。</small><button class="push" id="forward">继续阅读 →</button></div>
</section>
</div>
</main>
<footer><span>只供独立复核，锁定后由协调人另行对照。此页不登记编辑决定。</span><span id="stamp"></span></footer>
<script type="application/json" id="dataset">@@ITEMS@@</script>
<script>
"use strict";
const by=id=>document.getElementById(id);
const {items,base,batch,mode}=JSON.parse(by("dataset").textContent);
const fields=["split","conclusion","basis","calc"], pages=mode==="pages";
let entries=Object.create(null), cursor=0, dirty=false, version=0;
const filled=r=>r && fields.slice(0,3).every(k=>r[k].trim());
const label=r=>pages?"第 "+r.page+" 页":r.id;
const keys=(obj,want)=>obj && typeof obj==="object" && !Array.isArray(obj) &&
  Object.keys(obj).length===want.length && want.every(k=>Object.hasOwn(obj,k));
function say(s){by("msg").hidden=!s;by("msg").textContent=s}
by("kind").textContent=pages?"原页核读":"逐段核读";
by("context").hidden=pages;
by("stamp").textContent="第二稿 SHA-256　"+base;
by("bar").max=items.length;
for(const [i,r] of items.entries()){by("jump").add(new Option(label(r),String(i)))}
function meter(){
  const n=Object.values(entries).filter(filled).length;
  by("count").textContent="已填三栏　"+n+" / "+items.length;
  by("bar").value=n;
  by("state").textContent=dirty?"有改动，请保存草稿。":Object.keys(entries).length?"关闭前请核对下载文件。":"请在离开前保存草稿。";
  by("empty").disabled=n===items.length;
}
function mark(i){
  const r=items[i], a=entries[r.id];
  by("jump").options[i].textContent=(filled(a)?"✓ ":a?"… ":"")+label(r);
}
function show(i){
  cursor=i;
  const r=items[i], a=entries[r.id];
  by("location").textContent=pages?("第 "+(i+1)+" / "+items.length+" 处"):label(r);
  by("source").href="draft-2.pdf#page="+r.page;
  by("source").textContent="打开第 "+r.page+" 页 ↗";
  by("reading").textContent=pages?"请打开原页，自行找出需要核查的命题。跨页内容可连读前后页。":r.text;
  by("context").open=false;
  if(!pages){by("before").textContent="前段　"+r.before;by("after").textContent="后段　"+r.after}
  by("prev").disabled=!i;
  by("next").disabled=by("forward").disabled=i===items.length-1;
  by("jump").value=String(i);
  for(const k of fields)by(k).value=a?a[k]:"";
  meter();
}
function changed(){
  const id=items[cursor].id, r=Object.fromEntries(fields.map(k=>[k,by(k).value]));
  if(fields.some(k=>r[k].trim()))entries[id]=r;else delete entries[id];
  dirty=true;version++;mark(cursor);meter();say("");
}
for(const id of [...fields,"code"])by(id).oninput=changed;
by("jump").onchange=e=>show(Number(e.target.value));
by("prev").onclick=()=>show(cursor-1);
by("next").onclick=by("forward").onclick=()=>{show(cursor+1);window.scrollTo(0,0)};
by("empty").onclick=()=>{
  for(let j=1;j<=items.length;j++){
    const i=(cursor+j)%items.length;
    if(!filled(entries[items[i].id])){show(i);break}
  }
};
async function hash(s){
  const h=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(s));
  return Array.from(new Uint8Array(h),x=>x.toString(16).padStart(2,"0")).join("");
}
async function save(locked){
  const code=by("code").value.trim(), count=Object.keys(entries).length;
  if(locked){
    if(!code || !count){say("请填写复核代号，至少完成一处记录。");return}
    const gap=items.findIndex(r=>entries[r.id]&&!filled(entries[r.id]));
    if(gap!==-1){show(gap);say("这处还有空栏。请补齐前三栏，或先保存为草稿。");return}
    if(!confirm("本次锁定 "+count+" 处，另有 "+(items.length-count)+" 处未填。确认导出这部分记录？"))return;
  }
  const v=version;
  const body=JSON.stringify({batch,base,code,saved:new Date().toISOString(),locked,entries});
  try{
    const sha256=await hash(body);
    const link=document.createElement("a");
    link.href=URL.createObjectURL(new Blob(['{"record":'+body+',"sha256":"'+sha256+'"}'],{type:"application/json"}));
    link.download=mode+"-"+(locked?"locked":"draft")+"-"+sha256.slice(0,12)+".json";
    link.click();setTimeout(()=>URL.revokeObjectURL(link.href),30000);
    if(v===version)dirty=false;
    meter();say("请检查下载的 "+link.download+"。记录 SHA-256　"+sha256);
  }catch{say("无法在此浏览器生成摘要。请保留本页内容，用支持本地 Web Crypto 的浏览器打开。")}
}
by("save").onclick=()=>save(false);
by("lock").onclick=()=>save(true);
by("load").onclick=()=>by("file").click();
by("file").onchange=async e=>{
  const f=e.target.files[0], v=version;
  if(!f)return;
  e.target.value="";
  try{
    const doc=JSON.parse(await f.text()), r=doc.record;
    if(!keys(doc,["record","sha256"])||!keys(r,["batch","base","code","saved","locked","entries"])||
       r.batch!==batch||r.base!==base||typeof r.code!=="string"||typeof r.saved!=="string"||
       !r.entries||typeof r.entries!=="object"||Array.isArray(r.entries)||r.locked!==false||
       await hash(JSON.stringify(r))!==doc.sha256)throw Error();
    const valid=new Set(items.map(x=>x.id));
    for(const [id,a] of Object.entries(r.entries)){
      if(!valid.has(id)||!keys(a,fields)||!fields.every(k=>typeof a[k]==="string"))throw Error();
    }
    if(v!==version){say("载入期间出现新输入，未覆盖。请先保存。");return}
    if((dirty||Object.keys(entries).length)&&!confirm("用草稿替换当前页面上的全部记录？"))return;
    entries=Object.assign(Object.create(null),r.entries);by("code").value=r.code;dirty=false;version++;
    items.forEach((_,i)=>mark(i));
    show(Math.max(0,items.findIndex(x=>!filled(entries[x.id]))));
    say("已载入同批次草稿，摘要核对通过。");
  }catch{say("未载入。请核对批次、摘要和字段。锁定稿不能作为草稿导入。")}
};
window.addEventListener("beforeunload",e=>{if(dirty){e.preventDefault();e.returnValue=""}});
show(0);
</script>
</html>
"""
