// node render.js -> plita_post.png (2160x2700, 4:5)
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/banner.html');await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:__dirname+'/plita_post.png'});await b.close()})()
