// node overlay.js <outdir>: 60 transparent overlay frames (2 s at 30 fps); the last one is the static design
const {chromium}=require('playwright');(async()=>{const o=process.argv[2];const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+__dirname+'/overlay.html');await p.evaluate(()=>document.fonts.ready);
for(let i=0;i<60;i++){await p.evaluate(t=>at(t),i/30);await p.screenshot({path:`${o}/o${String(i).padStart(3,'0')}.png`,omitBackground:true})}
await b.close()})()
