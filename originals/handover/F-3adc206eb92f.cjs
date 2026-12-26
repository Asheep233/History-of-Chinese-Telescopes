const fs=require('fs');
(async()=>{
const kit=await import(require('url').pathToFileURL(require.resolve('@oai/artifact-tool')));
const doc=await kit.DocumentFile.importDocx(fs.readFileSync(process.argv[2]));
let c=new OffscreenCanvas(900,1200),ctx=c.getContext("2d"),p=kit.layoutDocumentPages(doc,ctx);
console.log(p.length,p[0].widthPx,p[0].heightPx,Object.keys(p[0].bodyElements[0]||{}));
let maps=await kit.preloadDocumentImageBitmaps(doc,p);
console.log("imgs",maps.size)
fs.mkdirSync("tmpWord",{recursive:true});let data=[];
for(let i=0;i<p.length;i++){
let w=p[i].widthPx,h=p[i].heightPx;
if(!i)console.log(JSON.stringify(p[i].bodyElements[0]).slice(0,330));
data.push([i+1,p[i].bodyElements.length,Math.max(...p[i].bodyElements.map(b=>(b.yPx||0)+(b.heightPx||0))),h]);
c=new OffscreenCanvas(Math.ceil(w),Math.ceil(h));ctx=c.getContext('2d');ctx.fillStyle="white";ctx.fillRect(0,0,c.width,c.height);
kit.drawDocumentToCtx(doc,ctx,{pageIndex:i,imageBitmaps:maps,clear:false});
fs.writeFileSync("tmpWord/"+(i+1)+".png",new Uint8Array(await(await c.convertToBlob({type:'image/png'})).arrayBuffer()));
if(i%15==0)console.log(i+1)
}
fs.writeFileSync('tmpWord/data.json',JSON.stringify(data))
})().catch(e=>{console.error(e.stack.slice(0,1100));process.exit(1)})

