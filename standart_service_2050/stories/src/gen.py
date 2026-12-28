import re
WA=re.search(r"WA\s*=\s*['\"`]([^'\"`]+)",open('../ss/web/map.js').read()).group(1)
R={'cyrillic':'U+0400-045F,U+0490-0491,U+2116','latin':'U+0000-00FF,U+2000-206F,U+2212'}
fc="".join(f"@font-face{{font-family:M;font-weight:{w};src:url(montserrat-{k}-{w}-normal.woff2);unicode-range:{r}}}" for w in(500,600,700,800) for k,r in R.items())
css=fc+'''*{margin:0;box-sizing:border-box}body{background:#000;font-family:M;color:#fff}
.s{position:relative;width:1080px;height:1920px;background:#16181C;overflow:hidden}.s>*{position:absolute}
.y{color:#FFD600}img{left:0;top:0;width:1080px;object-fit:cover;filter:saturate(.86) contrast(1.04)}
.g{left:0;top:0;width:1080px}.br{left:80px;top:256px;font-weight:700;font-size:32px;letter-spacing:.05em}
h1{left:80px;width:920px;font-weight:800;line-height:1.08;letter-spacing:-.01em}
p{left:80px;width:920px;font-weight:500;font-size:42px;line-height:1.38;color:#E9EBED;text-wrap:balance}
.r{left:80px;width:920px;display:flex;align-items:center;gap:32px;font-weight:600;font-size:42px;line-height:1.22}
.r svg{flex:none}.hr{left:80px;width:920px;height:2px;background:rgba(255,255,255,.14)}'''
BR='<div class=br>STANDART SERVICE <span class=y>2050</span></div>'
def ph(f,h,pos,a,b,d=.5): return f'<img src="p/{f}.jpg" style="height:{h}px;object-position:{pos}"><div class=g style="height:{h+2}px;background:linear-gradient(180deg,rgba(22,24,28,.8) 0,rgba(22,24,28,{d}) 300px,rgba(22,24,28,0) 460px,rgba(22,24,28,0) {a}px,rgba(22,24,28,.88) {b}px,#16181C 100%)"></div>'+BR
ck='<svg width=68 height=68 viewBox="0 0 68 68" fill=none><circle cx=34 cy=34 r=34 fill="#FFD600"/><path d="M20 35L30 45L49 24" stroke="#16181C" stroke-width=6 stroke-linecap=round stroke-linejoin=round /></svg>'
s1=f'''<div class=s id=s1>{ph("8297220",1200,"50% 78%",640,960)}
<h1 style="top:880px;font-size:96px">РАБОТЫ<br>ВЫПОЛНЕНЫ,<br><span class=y>А ОПЛАТА<br><span style="white-space:nowrap">НЕ ПОСТУПИЛА?</span></span></h1>
<div style="left:80px;top:1338px;width:120px;height:6px;background:#FFD600"></div>
<p style="top:1378px">Одной из причин задержки может быть неправильно оформленная исполнительная документация.</p></div>'''
rows=["Соответствие фактических объёмов смете","Полноту исполнительной документации","Согласование актов выполненных работ","Выполнение договорных обязательств"]
s2=f'<div class=s id=s2>{ph("8470842",900,"50% 10%",560,790,.8)}<h1 style="top:800px;font-size:64px;white-space:nowrap;line-height:1.14">Что важно проверить<br><span class=y>перед закрытием работ?</span></h1>'
for i,t in enumerate(rows):
    y=1012+i*146; s2+=f'<div class=r style="top:{y}px;height:118px">{ck}<span style="text-wrap:balance">{t}</span></div>'+(f'<div class=hr style="top:{y+132}px"></div>' if i<3 else '')
s2+='</div>'
gift='<svg style="flex:none" width=104 height=104 viewBox="0 0 92 92" fill=none stroke="#FFD600" stroke-width=5 stroke-linejoin=round stroke-linecap=round><rect x=10 y=30 width=72 height=17 rx=3 /><path d="M16 47V82H76V47M46 30V82M46 30C30 30 24 24 26 16C29 7 42 10 46 30C50 10 63 7 66 16C68 24 62 30 46 30"/></svg>'
s3=f'''<div class=s id=s3>{ph("8960990",1010,"50% 55%",640,870,.55)}
<h1 style="top:838px;font-size:74px;line-height:1.12;white-space:nowrap">ВЫ СТРОИТЕ —<br><span class=y>МЫ СОПРОВОЖДАЕМ!</span></h1>
<p style="top:1028px;font-size:37px;line-height:1.35;text-wrap:wrap"><b style="font-weight:700;color:#fff">STANDART SERVICE 2050</b>&nbsp;— комплексное <span style="white-space:nowrap">ПТО-сопровождение</span> строительных объектов.</p>
<div style="left:80px;top:1194px;width:920px;height:222px;border-radius:28px;border:2px solid rgba(255,214,0,.55);background:#1E2126;display:flex;align-items:center;gap:34px;padding:0 34px">{gift}
<div style="font-weight:500;font-size:33px;line-height:1.36"><span style="font-weight:700">До 20 января 2027 года —</span> <span class=y style="font-weight:800;white-space:nowrap">скидка 10%</span><br>на первые три месяца сопровождения при заключении договора.</div></div>
<div style="left:80px;top:1446px;width:920px;height:134px;border-radius:67px;background:#FFD600;color:#16181C;display:flex;align-items:center;justify-content:center;gap:24px;white-space:nowrap;font-weight:800;font-size:46px"><svg width=80 height=80 viewBox="0 0 24 24"><circle cx=12 cy=12 r=12 fill="#25D366"/><path fill="#fff" transform="translate(4.1 4.1) scale(.66)" d="{WA}"/></svg><span><span style="font-weight:700">WhatsApp:</span> +7 705 914 96 87</span></div></div>'''
open("c.html","w").write(f"<!doctype html><meta charset=utf8><style>{css}</style>{s1}{s2}{s3}")
