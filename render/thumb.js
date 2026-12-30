// サムネイル(1080x1920 の JPEG)を作る。 node render/thumb.js "<文字>" out.jpg [kaomoji|symbols]
const path=require("path"),{chromium}=require("playwright");
(async()=>{const [head,out,kind]=process.argv.slice(2);const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto("file://"+path.resolve(__dirname,"thumb.html"));await p.evaluate(()=>document.fonts.ready);
await p.evaluate(d=>setData(d),{head,kind});await p.screenshot({path:out,type:"jpeg",quality:90});await b.close();})()
.catch(e=>{console.error(e);process.exit(1);});
