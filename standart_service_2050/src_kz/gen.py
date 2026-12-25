s=open('../ss/web/o.html').read()
R={'cyrillic-ext':'U+0460-052F,U+1C80-1C8A,U+2DE0-2DFF,U+A640-A69F','cyrillic':'U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116','latin':'U+0000-00FF,U+2000-206F,U+2212'}
fc="".join(f"@font-face{{font-family:M;font-weight:{w};src:url(montserrat-{k}-{w}-normal.woff2);unicode-range:{r}}}" for w in(500,600,700,800) for k,r in R.items())
head=s[s.index('*{margin:0'):s.index('const S=[')].replace('#FFD21F','#FFD600')
mapb=s[s.index('// ---------- 6 map'):s.index('// ---------- 7 end card')].replace('#FFD21F','#FFD600')
subfn=s[s.index('S.forEach(([end,ws],i)'):s.index('// ---------- 1 special offer')]
mapb=mapb.replace('<div class="a big" style="top:1290px;font-size:66px"><div class=w>РАБОТАЕМ</div><br><div class=w>ПО ВСЕМУ</div><br><div class="w y" style="font-size:100px">КАЗАХСТАНУ</div></div>','<div class="a big" style="top:1270px;font-size:66px"><div class="w y" style="font-size:100px">ҚАЗАҚСТАН</div><br><div class=w style="font-size:80px">БОЙЫНША</div><br><div class=w style="font-size:50px;font-weight:700;margin-top:22px">қызмет көрсетеміз!</div></div>')
mapb=mapb.replace('[34.3,34.9,35.3]','[33.84,34.25,34.57]').replace('(t-33.98)/.28','(t-33.62)/.28').replace('(t-35.98)/.25','(t-35.5)/.25').replace('(t-34.05)/1','(t-33.68)/.9').replace('(t-34.7)/.7','(t-34.2)/.7').replace('34.65+i*.09','34.2+i*.08').replace('(t-34)/2.2','(t-33.6)/2.2')
body='''const S=[
[8.33,[['келісімшарт',7.08,1],['жасасып,',7.79]]],
[13.9,[['«СТАНДАРТ СЕРВИС 2050»',12.58,1],['ЖШС',13.2]]],
[15.7,[['құрылыс',13.9],['нысандарын',14.17],['сүйемелдеу',14.85],['бойынша',15.43]]],
[17.6,[['кешенді',15.75,1],['қызмет',16.41],['көрсетеді:',16.73]]],
[20.7,[['атқарушылық',19.57,1],['құжаттарды',20.17,1]]],
[22.3,[['дайындау',20.73],['және',21.25],['жүргізу;',21.47]]],
[24.1,[['жобалық',22.4,1],['және',22.81],['сметалық',22.99,1],['құжаттарды',23.55]]],
[25.55,[['салыстырып',24.15],['тексеру;',24.85]]],
[26.65,[['тапсырыс',25.67,1],['берушімен,',26.09,1]]],
[27.6,[['жобалаушымен',26.69,1]]],
[28.95,[['және',27.43+.18],['техникалық',27.7,1],['қадағалау',28.47,1]]],
[30.45,[['мамандарымен',28.97],['келісу;',29.61]]],
[32.1,[['құрылысты',30.62],['ұйымдастырушылық',31.03,1]]],
[33.62,[['және',32.1],['техникалық',32.22,1],['сүйемелдеу.',32.97,1]]],
[37.25,[['Жаңа',35.64],['жылдық',36.01],['тиімді',36.43,1],['ұсынысты',36.81,1]]],
[38.36,[['жіберіп',37.27],['алмаңыз!',37.65]]]];
'''+subfn+'''
const T3=(top,rows,a,b,st0,extra)=>{const e=$(`<div class="a big" style="top:${top}px">${rows.map(([t,z,y])=>`<div class="w${y?' y':''}" style="font-size:${z}px">${t}</div>`).join('<br>')}</div>`),W=words(e,st0);F.push(t=>{st(e,env(t,a,b));W(t)});return e};
const line=(top,w,a,b,z)=>{const l=$(`<div class=a style="left:${540-w/2}px;top:${top}px;width:${w}px;height:5px;background:#FFD600"></div>`);F.push(t=>{l.style.opacity=env(t,a,b);l.style.transform=`scaleX(${IO((t-z)/.6)})`})};
// 1 hook
T3(1090,[['ҚҰРЫЛЫС',104],['КОМПАНИЯЛАРЫНЫҢ',74],['НАЗАРЫНА!',104,1]],-.3,2.14,[.04,.4,1.3]);line(1405,420,0,2.14,1.35);
{const c=$('<svg class=a style="left:488px;top:965px" width=104 height=104 viewBox="0 0 120 120"><g class=ln style="stroke-width:5"><path d="M36 112V12M20 112H52M12 26H108M36 12L92 26M36 12L14 26"/><path class=ly d="M88 26V62M76 62H100V80H76Z"/></g></svg>');F.push(t=>{c.style.opacity=env(t,-.3,2.14);draw(c,(t+.1)/.8)})}
// 2 offer
{const s=$(`<svg class=a style="left:490px;top:965px" width=100 height=100 viewBox="0 0 100 100"><g class="ln ly">${[0,60,120].map(a=>`<path transform="rotate(${a} 50 50)" d="M50 6V94M38 16L50 28L62 16M38 84L50 72L62 84"/>`).join('')}</g></svg>`);F.push(t=>{s.style.opacity=env(t,2.15,4.05);draw(s,(t-2.15)/.7);s.style.transform=`rotate(${(t-2.15)*14}deg)`})}
T3(1085,[['АРНАЙЫ',88],['ЖАҢА ЖЫЛДЫҚ',90,1],['ҰСЫНЫС!',104]],2.15,4.05,[2.18,2.55,3.32]);line(1425,400,2.15,4.05,3.4);
// 3 calendar
{const c=$('<div class=a style="left:350px;top:900px;width:380px;height:300px;border-radius:26px;background:#fff;overflow:hidden;color:#15171B;text-align:center"><div style="height:82px;background:#FFD600;font-weight:800;font-size:38px;line-height:82px;letter-spacing:.06em">ҚАҢТАР</div><div style="position:relative;height:148px;overflow:hidden"><div id=dg style="position:absolute;left:0;width:100%;top:0">'+Array.from({length:20},(_,i)=>`<div style="height:148px;line-height:148px;font-weight:800;font-size:138px">${i+1}</div>`).join('')+'</div></div><div style="font-weight:700;font-size:36px;line-height:60px;color:#4a4e57">20.01.2027</div></div>');
const r=$('<svg class=a style="left:350px;top:876px" width=380 height=60><g fill="#15171B" stroke="#fff" stroke-width=5><rect x=46 y=4 width=20 height=50 rx=10 /><rect x=314 y=4 width=20 height=50 rx=10 /></g></svg>');
const e=$('<div class="a big" style="top:1228px"><div class=w style="font-size:50px;font-weight:700">2027 ЖЫЛДЫҢ</div><br><div class="w y" style="font-size:92px">20 ҚАҢТАРҒА</div><br><div class=w style="font-size:78px">ДЕЙІН</div></div>'),W=words(e,[4.15,5.58,6.62]);
F.push(t=>{const o=env(t,4.08,7.08),k=back((t-4.08)/.5);[c,r].forEach(q=>{st(q,o,(1-k)*60,1)});dg.style.transform=`translateY(${-148*19*IO((t-4.4)/1.25)}px)`;st(e,o);W(t)})}
// 4 first 3 months
{const e=$('<div class="a big" style="top:1010px;font-size:92px"><div class=w>АЛҒАШҚЫ</div><br><div class="w y" style="font-size:230px;line-height:.98">3</div><div class=w style="font-size:150px"> АЙ</div></div>'),W=words(e,[8.38,8.95,9.12]);
const b=$('<div class=a style="left:240px;top:1385px;width:600px;display:flex;gap:18px">'+[1,2,3].map(()=>'<div style="flex:1;height:14px;border-radius:7px;background:rgba(255,255,255,.28);overflow:hidden"><i style="display:block;height:100%;width:0;background:#FFD600"></i></div>').join('')+'</div>'),I=b.querySelectorAll('i');
F.push(t=>{const o=env(t,8.36,10.86,.25,.15);st(e,o);W(t);b.style.opacity=o;I.forEach((q,i)=>q.style.width=100*IO((t-8.7-i*.22)/.3)+'%')})}
T3(1430,[['сүйемелдеу қызметіне',54]],9.5,10.86,[9.56,10.23]);
// 5 discount
{const r=$('<svg class=a style="left:290px;top:905px" width=500 height=500 viewBox="0 0 500 500"><circle data-n=1 cx=250 cy=250 r=236 fill="rgba(14,16,20,.5)" stroke="rgba(255,255,255,.22)" stroke-width=5 /><circle class="ln ly" style="stroke-width:10" transform="rotate(-90 250 250)" cx=250 cy=250 r=236 /></svg>');
const n=$('<div class="a big y" style="top:1050px;font-size:152px"><span id=pc></span>%</div>'),h=$('<div class="a big" style="top:1228px;font-size:58px">ЖЕҢІЛДІК</div>'),z=$('<div class="a sub" style="top:1430px;left:105px">алыңыз!</div>');
F.push(t=>{const o=env(t,10.9,12.44),k=back((t-10.9)/.4);st(r,o,0,.8+.2*k);draw(r,E((t-11)/.5));pc.textContent='−'+Math.round(10*cl((t-11)/.42));const p=t>11.42?1+.1*Math.exp(-(t-11.42)*7)*Math.sin(cl((t-11.42)/.12)*1.57):1;st(n,o*E((t-10.95)/.2),0,(.7+.3*E((t-10.95)/.45))*p);st(h,o*E((t-11.45)/.25),(1-E((t-11.45)/.3))*22);st(z,o*E((t-11.98)/.25),(1-E((t-11.98)/.25))*22)})}
// services
const IC=['<path d="M20 30H100V84H20ZM8 98H112"/><path class=ly d="M38 66L52 52L64 62L84 44"/>','<path d="M30 10H74L94 30V110H30Z"/><path class=ly d="M46 54H78M46 72H78M46 90H66"/>','<path d="M14 16H66V104H14ZM54 16H106V104H66"/><path class=ly d="M26 60L36 70L54 48"/>','<circle cx=36 cy=38 r=16 /><circle cx=84 cy=38 r=16 /><path d="M10 96C10 64 62 64 62 96M58 96C58 64 110 64 110 96"/>','<path d="M36 112V12M20 112H52M12 26H108M36 12L92 26M36 12L14 26"/><path class=ly d="M88 26V62M76 62H100V80H76Z"/>'];
const A=[17.7,19.55,22.38,25.65,30.58,33.62];
[['ПТО ҚЫЗМЕТТЕРІ'],['АТҚАРУШЫЛЫҚ ҚҰЖАТТАР'],['ЖОБА ЖӘНЕ СМЕТА'],['КЕЛІСУ'],['ҚҰРЫЛЫСТЫ СҮЙЕМЕЛДЕУ']].forEach(([n],i)=>{const a=A[i],b=A[i+1]-.02;
 const e=$(`<div class=a style="left:90px;top:300px;display:flex;align-items:center;gap:32px"><svg width=112 height=112 viewBox="0 0 120 120"><g class=ln style="stroke-width:5">${IC[i]}</g></svg><div><div class=y style="font-weight:800;font-size:40px">0${i+1}</div><div style="font-weight:700;font-size:38px;line-height:1.15;max-width:640px;letter-spacing:.02em">${n}</div></div></div>`);
 F.push(t=>{const o=env(t,a,b,.3,.18);st(e,o,0,1,(1-E((t-a)/.45))*-36);draw(e,(t-a)/.8)})});
{const b=$('<div class=a style="left:90px;top:446px;width:780px;display:flex;gap:12px">'+Array(5).fill('<div style="flex:1;height:5px;background:rgba(255,255,255,.3)"><i style="display:block;height:100%;background:#FFD600"></i></div>').join('')+'</div>'),I=b.querySelectorAll('i');
F.push(t=>{b.style.opacity=env(t,17.7,33.7);I.forEach((q,i)=>q.style.width=100*cl((t-A[i])/(A[i+1]-A[i]-.1))+'%')})}
T3(1130,[['КЕШЕНДІ',84],['ПТО',170,1],['ҚЫЗМЕТТЕРІ;',84]],17.7,19.5,[17.75,18.16,18.55]);
// whatsapp
{const g=$(`<svg class=a style="left:465px;top:965px" width=150 height=150 viewBox="0 0 24 24"><circle cx=12 cy=12 r=12 fill="#25D366"/><path fill="#fff" transform="translate(4.1 4.1) scale(.66)" d="${WA}"/></svg>`);F.push(t=>{const k=back((t-38.92)/.4);st(g,env(t,38.9,40.2),0,.5+.5*k)})}
T3(1140,[['Дәл қазір',58],['WHATSAPP-ҚА',104,1],['ЖАЗЫҢЫЗ!',104]],38.38,40.2,[38.42,38.98,39.44]);
'''+mapb+'''
// end card
{const G=Array.from({length:11},(_,i)=>`<path d="M${i*108} 0V1920"/>`).join('')+Array.from({length:18},(_,i)=>`<path d="M0 ${i*108}H1080"/>`).join('');
const m=$(`<div class="a full"><svg width=1080 height=1920 style="position:absolute;left:0;top:0;opacity:.05"><g stroke="#fff" stroke-width=1.5>${G}</g></svg><canvas id=sn width=1080 height=1920 style="position:absolute"></canvas></div>`);
const T=(h,z,y,o)=>{const e=$(`<div class="a big" style="left:60px;width:960px;${y}">${h}</div>`);F.push(t=>{const p=E((t-z)/.5);st(e,E((t-39.98)/.3)*p,(1-p)*(o||34))});return e};
const R=Array.from({length:34},(_,i)=>[(i*397)%1080,(i*761)%1920,1.5+(i%4)*.9,40+(i%5)*16]);
F.push(t=>{m.style.opacity=.996*E((t-39.98)/.35);const g=sn.getContext('2d');g.clearRect(0,0,1080,1920);g.fillStyle='rgba(255,255,255,.3)';R.forEach(([x,y,r,v])=>{g.beginPath();g.arc(x+14*Math.sin(t*1.2+y),(y+v*(t-39))%1920,r,0,7);g.fill()})});
T('СТАНДАРТ СЕРВИС <span class=y>2050</span>',40.2,'top:350px;font-size:66px;letter-spacing:.01em');
{const l=$('<div class=a style="left:440px;top:455px;width:200px;height:5px;background:#FFD600"></div>');F.push(t=>{l.style.opacity=t>40.3?1:0;l.style.transform=`scaleX(${IO((t-40.4)/.6)})`})}
T('АРНАЙЫ ЖАҢА ЖЫЛДЫҚ ҰСЫНЫС',40.5,'top:500px;font-size:46px;font-weight:700;letter-spacing:.02em');
{const c=$('<div class="a big y" style="left:60px;width:960px;top:585px;font-size:290px;line-height:1"><span id=p2></span>%</div>');F.push(t=>{p2.textContent=Math.round(10*E((t-40.75)/.5));st(c,cl((t-40.75)/.2),0,(.8+.2*back((t-40.75)/.6))*(1+(t>41.4?.01*(t-41.4):0)))})}
T('ЖЕҢІЛДІК',41,'top:870px;font-size:92px');
T('Алғашқы 3 айға',41.5,'top:1000px;font-size:54px;font-weight:700');
T('2027 жылдың 20 қаңтарына дейін',41.85,'top:1080px;font-size:44px;font-weight:600');
T('Қазақстан бойынша қызмет көрсетеміз!',42.2,'top:1145px;font-size:40px;font-weight:600');
const w=$(`<div class=a style="left:90px;top:1255px;width:900px;height:150px;border-radius:75px;background:#FFD600;color:#15171B;display:flex;align-items:center;justify-content:center;gap:24px;font-weight:800;font-size:39px;white-space:nowrap"><svg id=wi width=80 height=80 viewBox="0 0 24 24"><circle cx=12 cy=12 r=13.4 fill="#25D366"/><path fill="#fff" transform="translate(3.4 3.4) scale(.717)" d="${WA}"/></svg><span>Дәл қазір WhatsApp-қа жазыңыз!</span></div>`);
F.push(t=>{const k=back((t-42.9)/.5),pu=t>43.7?.022*Math.pow(Math.sin((t-43.7)*Math.PI/.9),2):0;w.style.opacity=cl((t-42.9)/.2);w.style.transform=`scale(${.85+.15*k+pu})`;wi.style.transform=`rotate(${t>43.6?10*Math.sin((t-43.6)*18)*Math.exp(-((t-43.6)%1.3)*4):0}deg)`})}
window.seek=t=>{shade.style.opacity=t<33.8?1:.8;shadeT.style.opacity=env(t,17.6,33.75);F.forEach(f=>f(t))};
window.ready=document.fonts.ready.then(()=>Promise.all([500,600,700,800].flatMap(w=>['Ж','A','Қ'].map(c=>document.fonts.load(w+' 40px M',c)))));
</script>'''
open('web/o.html','w').write('<!doctype html><meta charset=utf8><style>'+fc+head+body)
