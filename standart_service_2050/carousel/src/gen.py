import json,os
R={'cyrillic':'U+0400-045F,U+0490-0491,U+2116','latin':'U+0000-00FF,U+2000-206F,U+2212'}
fc="".join(f"@font-face{{font-family:M;font-weight:{w};src:url(montserrat-{k}-{w}-normal.woff2);unicode-range:{r}}}" for w in(500,600,700,800) for k,r in R.items())
# photo, object-position per slide (overridable by photos.json)
P={"1":["p/cov3.jpg","50% 0%"],"2":["p/s2.jpg","70% 30%"],"3":["p/h6285149.jpg","60% 22%"],"4":["p/s4.jpg","50% 40%"]}
if os.path.exists("photos.json"): P.update(json.load(open("photos.json")))
css=fc+'''*{margin:0;box-sizing:border-box}body{background:#000;font-family:M;color:#fff}
.s{position:relative;width:1080px;height:1440px;background:#16181C;overflow:hidden}
.s>*{position:absolute}.y{color:#FFD600}
.ph{left:0;top:0;width:1080px;object-fit:cover;filter:saturate(.86) contrast(1.04) brightness(.97)}
.br{left:80px;top:70px;font-weight:700;font-size:28px;letter-spacing:.05em}
.ar{right:80px;bottom:76px;width:92px;height:92px;border-radius:50%;background:#FFD600}
.n{font-weight:800;font-size:46px;color:#FFD600;line-height:1}
h2{font-weight:800;font-size:54px;line-height:1.08;letter-spacing:-.005em}
p{text-wrap:balance;font-weight:500;font-size:35px;line-height:1.38;color:#E3E5E8}
.b{left:80px;width:920px;display:grid;grid-template-columns:112px 1fr}
#s3 h2{font-size:48px;white-space:nowrap}#s3 p{font-size:33px;line-height:1.34;margin-top:10px}#s3 .n{font-size:42px}
.b p{margin-top:14px}.hr{left:80px;width:920px;height:2px;background:rgba(255,255,255,.14)}'''
AR='<div class=ar><svg viewBox="0 0 92 92" fill=none stroke="#16181C" stroke-width=5 stroke-linecap=round stroke-linejoin=round><path d="M27 46H64M50 31L65 46L50 61"/></svg></div>'
BR='<div class=br>STANDART SERVICE <span class=y>2050</span></div>'
ph=lambda k,h:f'<img class=ph src="{P[k][0]}" style="height:{h}px;object-position:{P[k][1]}">'
bl=lambda top,n,t,x:f'<div class=b style="top:{top}px"><div class=n style="padding-top:5px">{n}</div><div><h2>{t}</h2><p>{x}</p></div></div>'
s1=f'''<div class=s id=s1>{ph("1",1060)}<div style="inset:0;background:linear-gradient(180deg,rgba(22,24,28,.72) 0,rgba(22,24,28,0) 210px,rgba(22,24,28,0) 540px,rgba(22,24,28,.86) 850px,#16181C 1010px)"></div>{BR}
<div class=y style="left:76px;top:770px;font-weight:800;font-size:330px;line-height:1;letter-spacing:-.04em">5</div>
<div style="left:296px;top:954px;font-weight:800;font-size:82px;line-height:1;letter-spacing:-.01em">ПРЕИМУЩЕСТВ</div>
<div style="left:80px;top:1108px;font-weight:700;font-size:58px;line-height:1.18">ПРОФЕССИОНАЛЬНОГО<br><span class=y>ПТО-СОПРОВОЖДЕНИЯ</span></div>{AR}</div>'''
s2=f'''<div class=s id=s2><img class=ph src="p/s2.jpg" style="height:720px;width:640px;object-position:82% 0"><img class=ph src="p/h6285150.jpg" style="left:648px;width:432px;height:720px;object-position:62% 50%"><div style="left:0;top:0;width:1080px;height:722px;background:linear-gradient(180deg,rgba(22,24,28,.82) 0,rgba(22,24,28,.5) 95px,rgba(22,24,28,0) 220px,rgba(22,24,28,0) 500px,#16181C 100%)"></div>{BR}
{bl(742,"01.","ЭКОНОМИЯ ВРЕМЕНИ","Берём на себя работу с&nbsp;документацией, чтобы вы могли сосредоточиться на строительстве.")}
<div class=hr style="top:1010px"></div>
{bl(1052,"02.","КОНТРОЛЬ РАСХОДОВ","Проверяем проекты, сметы и&nbsp;объёмы работ, помогая выявить возможные ошибки.")}{AR}</div>'''
s3=f'''<div class=s id=s3>{ph("3",610)}<div style="left:0;top:0;width:1080px;height:612px;background:linear-gradient(180deg,rgba(22,24,28,.88) 0,rgba(22,24,28,.6) 95px,rgba(22,24,28,0) 230px,rgba(22,24,28,0) 430px,#16181C 100%)"></div>{BR}
{bl(624,"03.","СНИЖЕНИЕ РИСКОВ","Помогаем предотвратить ошибки в&nbsp;документации и&nbsp;задержки согласования.")}
<div class=hr style="top:820px"></div>
{bl(852,"04.","СИСТЕМНЫЙ ПОДХОД","Организуем документальное сопровождение на всех этапах строительства.")}
<div class=hr style="top:1048px"></div>
{bl(1080,"05.","КОМАНДА СПЕЦИАЛИСТОВ","Комплексное сопровождение одного или нескольких объектов одновременно.")}{AR}</div>'''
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
s4=f'''<div class=s id=s4>{ph("4",1440)}<div style="inset:0;background:linear-gradient(180deg,rgba(22,24,28,.74),rgba(22,24,28,.84) 45%,rgba(22,24,28,.95) 100%)"></div>
<svg style="left:0;top:0" width=1080 height=1440><defs><radialGradient id=gl><stop offset=0 stop-color="#FFD600" stop-opacity=.55 /><stop offset=1 stop-color="#FFD600" stop-opacity=0 /></radialGradient></defs>{sn}{wire(-20,20,560,10,46,8)}{wire(560,10,1100,34,42,8)}{fl}</svg>
<div style="left:80px;top:178px;font-weight:800;font-size:66px;line-height:1.12;white-space:nowrap">НАЧНИТЕ 2027 ГОД<br>С ВЫГОДНОГО<br>СОТРУДНИЧЕСТВА!</div>
<div class=y style="left:62px;top:420px;font-weight:800;font-size:330px;line-height:1.05;letter-spacing:-.045em;white-space:nowrap">−10%</div>
<p style="left:80px;top:790px;width:920px;font-size:40px;color:#fff">На первые три месяца <span style="white-space:nowrap">ПТО-сопровождения</span> при заключении договора <b class=y style="font-weight:700">до&nbsp;20&nbsp;января 2027&nbsp;года.</b></p>
<div class=hr style="top:1000px"></div>
<div style="left:80px;top:1042px;font-weight:800;font-size:58px;white-space:nowrap">STANDART SERVICE <span class=y>2050</span></div>
<p style="left:80px;top:1122px;font-size:38px">Работаем по всему Казахстану!</p>
<div style="left:80px;top:1220px;width:920px;height:136px;border-radius:68px;background:#FFD600;color:#16181C;display:flex;align-items:center;justify-content:center;gap:26px;font-weight:800;font-size:62px;white-space:nowrap"><svg width=70 height=78 viewBox="0 0 70 78" fill=none stroke="#16181C" stroke-width=6 stroke-linecap=round stroke-linejoin=round><rect x=27 y=4 width=39 height=70 rx=8 /><path d="M42 63H51M4 39H40M29 27L41 39L29 51"/></svg>+7 705 914 96 87</div></div>'''
open("c.html","w").write(f"<!doctype html><meta charset=utf8><style>{css}</style>{s1}{s2}{s3}{s4}")
