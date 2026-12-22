// node render.js -> sv_story.png (2160x3840, 9:16)
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/banner.html');await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:__dirname+'/sv_story.png'});await b.close()})()
