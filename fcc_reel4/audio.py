"""python audio.py source.mp4 out.wav : voice + synthesized energetic beat (ducked) + 5 soft accents. Everything is generated here, no samples."""
import sys,subprocess as sp,numpy as np,wave
SR=48000; DUR=20.2; N=int(SR*DUR); rng=np.random.default_rng(3)
raw=sp.run(['ffmpeg','-v','error','-i',sys.argv[1],'-af','highpass=f=70,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000','-ac','2','-f','f32le','-'],capture_output=True).stdout
v=np.frombuffer(raw,'f4').reshape(-1,2)[:N]; v=np.pad(v,((0,N-len(v)),(0,0))).astype('f8')
v*=np.clip((6.40-np.arange(N)/SR)/.05,0,1)[:,None]   # only the opening line is spoken
hz=lambda m:440*2**((m-69)/12)
def add(b,t,x,g=1,pan=0):
    i=int(t*SR); x=x[:max(0,N-i)]; b[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2); b[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)
def piano(m,d=3.2):
    t=np.arange(int(d*SR))/SR; f=hz(m); x=sum(a*np.sin(2*np.pi*f*k*(1+.0003*k*k)*t)*np.exp(-t*(1.1+.9*k)) for k,a in((1,1),(2,.32),(3,.12),(4,.05)))
    return x*np.minimum(1,t/.012)*np.minimum(1,(d-t)/.1)
def pad(ms,d):
    t=np.arange(int(d*SR))/SR; x=sum(np.sin(2*np.pi*hz(m)*(1+e)*t+rng.uniform(0,6)) for m in ms for e in(-.0012,.0012))
    return x*np.minimum(1,t/1.0)*np.minimum(1,(d-t)/1.0)/len(ms)
def verb(x,d,wet):
    n=int(d*SR); L=1<<int(np.ceil(np.log2(len(x)+n))); o=x.copy()
    for c in(0,1):
        ir=rng.standard_normal(n)*np.exp(-6*np.arange(n)/n); ir=np.convolve(ir,np.ones(10)/10,'same'); ir/=np.sqrt((ir**2).sum())
        o[:,c]+=wet*np.fft.irfft(np.fft.rfft(x[:,c],L)*np.fft.rfft(ir,L),L)[:len(x)]
    return o
# energetic beat, 131 bpm; a downbeat lands on the first factory shot (6.64 s), where the full groove starts
bt=60/131; D0=6.64; t00=D0-4*bt*4; dr=np.zeros((N,2)); mu=np.zeros((N,2))
def filt(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4),len(x))
def tt(d): return np.arange(int(d*SR))/SR
t=tt(.32); kick=np.sin(2*np.pi*(48*t+110*(1-np.exp(-t*32))/32))*np.exp(-t*11)+.25*filt(rng.standard_normal(len(t)),1500,6000)*np.exp(-t*220)
t=tt(.22); clap=filt(rng.standard_normal(len(t)),900,6500)*(np.exp(-t*26)+.6*np.exp(-((t-.012)/.004)**2)+.6*np.exp(-((t-.024)/.004)**2)); clap/=abs(clap).max()
t=tt(.06); hat=filt(rng.standard_normal(len(t)),7000,14000)*np.exp(-t*85); hat/=abs(hat).max()
t=tt(.2); ohat=filt(rng.standard_normal(len(t)),6500,13000)*np.exp(-t*20); ohat/=abs(ohat).max()
def bass(m,d):
    t=tt(d); f=hz(m); x=np.tanh(1.8*(np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)+.2*np.sin(6*np.pi*f*t))); return x*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.03)
def stab(ms):
    t=tt(.28); x=sum(sum(np.sin(2*np.pi*hz(m)*k*(1+e)*t)/k for k in range(1,7)) for m in ms for e in(-.002,.002)); return filt(x,180,2600)*np.exp(-t*13)*np.minimum(1,t/.004)/len(ms)
CH=[([52,55,59],28),([55,59,62],31),([57,60,64],33),([48,52,55],36)]
END=D0+24*bt
for k in range(0,400):
    t=t00+k*bt/4; q=k%16; bar_i=k//16
    if t<0 or t>=END-.01: continue
    full=t>=D0-.01; fill=D0-2*bt<=t<D0-.01; ch,ba=CH[bar_i%4]
    if q%4==0 and not fill: add(dr,t,kick,.95 if full else .6)
    if full and q in(4,12): add(dr,t,clap,.42)
    if q%4==2: add(dr,t,ohat if full else hat,.17 if full else .16,.15)
    elif full: add(dr,t,hat,.10 if q%2 else .07,-.25)
    if fill: add(dr,t,clap,.10+.05*(t-(D0-2*bt))/bt)
    if q in((0,3,6,8,11,14) if full else (0,8)): add(mu,t,bass(ba+(12 if q in(6,14) else 0),bt*.6),.34)
    if q in((2,5,10,13) if full else (2,10)): add(mu,t,stab(ch),.17 if full else .11,.2 if q%4==2 else -.2)
u=tt(1.6); rise=filt(rng.standard_normal(len(u)),1500,9000)*(u/1.6)**3; add(dr,D0-1.6,rise/abs(rise).max(),.16)
u=tt(1.4); cr=filt(rng.standard_normal(len(u)),3500,13000)*np.exp(-u*3.2); cr/=abs(cr).max()
add(dr,D0,cr,.24); add(dr,END,cr,.2); add(dr,END,kick,.95); add(mu,END,bass(33,.5),.34)
T=np.arange(N)/SR; ph=np.mod(T-t00,bt); mu*=(1-.5*np.exp(-ph*11))[:,None]    # pump with the kick
mus=dr+verb(mu,.6,.12); mus*=(np.minimum(1,T/.05)*np.minimum(1,(DUR-T)/.4))[:,None]
sfx=np.zeros((N,2))
def whoosh(d=.32):
    n=int(d*SR); x=rng.standard_normal(n); X=np.fft.rfft(x); f=np.fft.rfftfreq(n,1/SR); X*=np.exp(-((np.log2(np.maximum(f,1)/1400))**2)/1.1); x=np.fft.irfft(X,n); return x/abs(x).max()*np.sin(np.pi*np.linspace(0,1,n)**1.6)**2
def pop(f=420):
    t=np.arange(int(.22*SR))/SR; return np.sin(2*np.pi*(f*t+90*(1-np.exp(-t*45))/45*3))*np.exp(-t*24)*np.minimum(1,t/.003)
def bell(m,d=1.3):
    t=np.arange(int(d*SR))/SR; f=hz(m); return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*2.01*f*t)*np.exp(-t*4)+.12*np.sin(2*np.pi*3.9*f*t)*np.exp(-t*9))*np.exp(-t*4.2)*np.minimum(1,t/.004)
import re; SH=re.search(r'SH=\[.*?\)\]\n',open(__file__.replace('audio','montage')).read(),re.S).group(0)
for i,(k,m) in enumerate(re.findall(r"\(b\((-?\d+)\),\d+,[^,]+,'(\w+)'",SH)):      # a light whoosh under every moving transition
    if m!='cut': add(sfx,D0+int(k)*bt-.19,whoosh(.30 if m[0]=='z' else .36),.12,.25*(-1)**i)
t=tt(.5); thud=np.sin(2*np.pi*(55*t+80*(1-np.exp(-t*28))/28))*np.exp(-t*9)+.5*filt(rng.standard_normal(len(t)),300,3500)*np.exp(-t*45)
add(sfx,D0,thud,.40); add(sfx,END,thud,.35)     # GOST stamp hits
add(sfx,END+.12,bell(81,.6),.16); add(sfx,END+.26,bell(88,1.2),.16)
sfx=verb(sfx,.7,.15)
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
def smooth(x,s):
    k=int(s*SR); c=np.cumsum(np.pad(x,(k,k),'edge')); return (c[2*k:]-c[:-2*k])/(2*k)
e=smooth(abs(v).mean(1),.18); g=1-.35*np.clip(e/np.percentile(e[:int(6.4*SR)],60),0,1)          # gentle ducking
hp=lambda x:filt(x.mean(1),350,9000)
Q=int(6.4*SR); up=np.stack([filt(mus[:,c],300,13000) for c in(0,1)],1); lo=mus-up                 # split so the beat is audible on phone speakers
up*=10**((rms(hp(v[:Q]))-15-rms(hp(up[:Q])))/20); lo*=10**((rms(v[:Q])-14-rms(lo[:Q]))/20)
mus=(up+lo)*(g*(1+1.0*np.clip((T-D0+.02)/.02,0,1)))[:,None]      # full level once the voice is over
print('voice %.1f music %.1f'%(rms(v),rms(mus)))
print('phone band: voice %.1f  music %.1f dB'%(rms(hp(v)),rms(hp(mus))))
mix=v+mus+sfx; mix=np.tanh(mix*.98/1.0*1.0) if abs(mix).max()>.95 else mix
w=wave.open(sys.argv[2],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-.98,.98)*32767).astype('<i2').tobytes())
