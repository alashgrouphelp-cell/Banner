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

def ic(ok): return '<svg style="flex:none" width=50 height=50 viewBox="0 0 68 68" fill=none>'+('<circle cx=34 cy=34 r=34 fill="#FFD600"/><path d="M20 35L30 45L49 24" stroke="#16181C" stroke-width=7 stroke-linecap=round stroke-linejoin=round />' if ok else '<circle cx=34 cy=34 r=32 stroke="#8A9099" stroke-width=4 /><path d="M24 24L44 44M44 24L24 44" stroke="#8A9099" stroke-width=6 stroke-linecap=round />')+'</svg>'
s1=f'''<div class=s id=s1>{ph("38450714",1180,"50% 0%",600,1010,.86)}
<h1 style="top:890px;font-size:88px;white-space:nowrap">ГОД<br>ЗАКАНЧИВАЕТСЯ.</h1>
<h1 style="top:1100px;font-size:72px;line-height:1.12;white-space:nowrap"><span class=y>ДОКУМЕНТЫ ПО<br>ОБЪЕКТУ ЗАКРЫТЫ?</span></h1></div>'''
def card(y,t,rows,ok):
    b='border:2px solid rgba(255,214,0,.6);background:#1E2126' if ok else 'background:#1E2126'
    return f'<div style="left:80px;top:{y}px;width:920px;height:392px;border-radius:28px;{b};padding:32px 38px"><div style="font-weight:800;font-size:46px;white-space:nowrap;margin-bottom:24px" class="{"y" if ok else ""}">{t}</div>'+"".join(f'<div style="display:flex;align-items:center;gap:24px;height:78px;font-weight:{600 if ok else 500};font-size:36px;color:{"#fff" if ok else "#B9BEC5"};white-space:nowrap">{ic(ok)}<span>{r}</span></div>' for r in rows)+'</div>'
s2=f'''<div class=s id=s2>{ph("6474492",800,"50% 27%",540,720,.8)}
{card(764,"БЕЗ ПТО",["Документы собирают в конце","Объёмы расходятся со сметой","Согласование затягивается"],0)}
{card(1184,"С НАМИ",["Ведём документы по ходу работ","Сверяем объёмы со сметой","Помогаем избежать задержек"],1)}</div>'''
import random,math
random.seed(5)
sn="".join(f'<circle cx={random.randint(0,1080)} cy={random.randint(0,1440)} r={random.choice([2,2,3,3,4,6])} fill="#fff" opacity={random.uniform(.15,.55):.2f} />' for _ in range(70))
def wire(x0,y0,x1,y1,sag,n):
    o=f'<path d="M{x0} {y0}Q{(x0+x1)/2} {(y0+y1)/2+2*sag} {x1} {y1}" fill=none stroke="#4b4f57" stroke-width=3 />'
    for i in range(1,n):
        t=i/n;x=(1-t)**2*x0+2*t*(1-t)*(x0+x1)/2+t*t*x1;y=(1-t)**2*y0+2*t*(1-t)*((y0+y1)/2+2*sag)+t*t*y1
        o+=f'<circle cx={x:.0f} cy={y+11:.0f} r=34 fill="url(#gl)"/><ellipse cx={x:.0f} cy={y+12:.0f} rx=7 ry=10 fill="#FFE98A"/>'
    return o
fl="".join(f'<g transform="translate({x} {y}) scale({k}) rotate({r})" stroke="#fff" stroke-width=3 stroke-linecap=round fill=none opacity={o}>'+"".join(f'<path transform="rotate({a})" d="M0 0V-46M-11 -40L0 -29L11 -40M-9 -24L0 -15L9 -24"/>' for a in range(0,360,60))+'</g>' for x,y,k,r,o in((952,318,1.15,8,.5),(1010,560,.6,20,.35),(890,700,.45,0,.3)))

s3=f'''<div class=s id=s3>{ph("34637957",1000,"50% 20%",460,860,.6)}
<svg style="left:0;top:0" width=1080 height=1440><defs><radialGradient id=gl><stop offset=0 stop-color="#FFD600" stop-opacity=.55 /><stop offset=1 stop-color="#FFD600" stop-opacity=0 /></radialGradient></defs>{sn}{wire(-20,20,560,10,46,8)}{wire(560,10,1100,34,42,8)}</svg>
<h1 style="top:706px;font-size:68px;line-height:1.12;white-space:nowrap">НАЧНИТЕ 2027 ГОД<br>С ПОРЯДКА<br>В ДОКУМЕНТАХ</h1>
<div class=y style="left:66px;top:930px;font-weight:800;font-size:264px;line-height:1.05;letter-spacing:-.045em;white-space:nowrap">−10%</div>
<p style="top:1222px;font-size:38px;line-height:1.36;text-wrap:wrap">на первые три месяца <span style="white-space:nowrap">ПТО-сопровождения</span> при&nbsp;заключении договора <b class=y style="font-weight:700;white-space:nowrap">до 20 января 2027 года</b></p>
<div style="left:80px;top:1446px;width:920px;height:134px;border-radius:67px;background:#FFD600;color:#16181C;display:flex;align-items:center;justify-content:center;gap:24px;white-space:nowrap;font-weight:800;font-size:46px"><svg width=80 height=80 viewBox="0 0 24 24"><circle cx=12 cy=12 r=12 fill="#25D366"/><path fill="#fff" transform="translate(4.1 4.1) scale(.66)" d="{WA}"/></svg><span><span style="font-weight:700">WhatsApp:</span> +7 705 914 96 87</span></div></div>'''
open("c.html","w").write(f"<!doctype html><meta charset=utf8><style>{css}</style>{s1}{s2}{s3}")
