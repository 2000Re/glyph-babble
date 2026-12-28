const fs=require("fs"),path=require("path"),{spawn}=require("child_process"),{chromium}=require("playwright");
(async()=>{const [dp,out,only]=process.argv.slice(2);const d=JSON.parse(fs.readFileSync(dp));
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto("file://"+path.resolve(__dirname,"page.html"));await p.evaluate(()=>document.fonts.ready);await p.evaluate(d=>setData(d),d);
if(only){for(const t of only.split(",")){await p.evaluate(t=>render(t),+t);await p.screenshot({path:`${out}_${t}.png`});}await b.close();return;}
const FPS=30,N=Math.round(d.length*FPS);
const ff=spawn("ffmpeg",["-y","-loglevel","error","-f","image2pipe","-framerate","30","-i","-","-c:v","libx264","-pix_fmt","yuv420p","-crf","20",out],{stdio:["pipe","inherit","inherit"]});
const done=new Promise((ok,ng)=>ff.on("close",c=>c===0?ok():ng(new Error("ffmpeg"))));
for(let i=0;i<N;i++){await p.evaluate(t=>render(t),i/FPS);const buf=await p.screenshot({type:"png"});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once("drain",r));}
ff.stdin.end();await done;await b.close();})().catch(e=>{console.error(e);process.exit(1);});
