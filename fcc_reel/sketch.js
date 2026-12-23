const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:2480,height:1200}});await p.goto('file://'+__dirname+'/sketch.html?d='+process.argv[2]);await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:process.argv[3],fullPage:true});await b.close()})()
