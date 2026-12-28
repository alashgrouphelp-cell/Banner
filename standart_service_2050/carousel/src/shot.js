const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1440}});await p.goto('file://'+process.cwd()+'/c.html');await p.evaluate(()=>document.fonts.ready);
for(let i=1;i<5;i++)await p.locator('#s'+i).screenshot({path:`out/slide_${i}.png`});await b.close()})()
