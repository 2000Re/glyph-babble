// サムネイル(1080x1920 の JPEG)を作る。 node render/thumb.js "<文字>" out.jpg
const path=require("path"),{chromium}=require("playwright");
(async()=>{const [head,out]=process.argv.slice(2);const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto("file://"+path.resolve(__dirname,"thumb.html"));await p.evaluate(()=>document.fonts.ready);
await p.evaluate(h=>setData({head:h}),head);await p.screenshot({path:out,type:"jpeg",quality:90});await b.close();})()
.catch(e=>{console.error(e);process.exit(1);});
