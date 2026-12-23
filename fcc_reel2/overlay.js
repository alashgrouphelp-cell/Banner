// node overlay.js outdir from to
const {chromium}=require('playwright');(async()=>{const [,,o,a,z]=process.argv;const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+__dirname+'/overlay.html');await p.evaluate(()=>document.fonts.ready);
if(a=='0')console.log('overflow',JSON.stringify(await p.evaluate(()=>overflow())),'groups',await p.evaluate(()=>G.length));
await p.evaluate(()=>{last=-2});
for(let i=+a;i<+z;i++){await p.evaluate(t=>at(t),i/30);await p.screenshot({path:`${o}/o${String(i).padStart(4,'0')}.png`,omitBackground:true})}
await b.close()})()
