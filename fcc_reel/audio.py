"""python audio.py source.mp4 out.wav : voice + synthesized calm music (ducked) + 5 soft accents. Everything is generated here, no samples."""
import sys,subprocess as sp,numpy as np,wave
SR=48000; N=SR*36; rng=np.random.default_rng(3)
raw=sp.run(['ffmpeg','-v','error','-i',sys.argv[1],'-af','highpass=f=70,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000','-ac','2','-f','f32le','-'],capture_output=True).stdout
v=np.frombuffer(raw,'f4').reshape(-1,2)[:N]; v=np.pad(v,((0,N-len(v)),(0,0))).astype('f8')
hz=lambda m:440*2**((m-69)/12)
def add(b,t,x,g=1,pan=0):
    i=int(t*SR); x=x[:max(0,N-i)]; b[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2); b[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)
def piano(m,d=3.2):
    t=np.arange(int(d*SR))/SR; f=hz(m); x=sum(a*np.sin(2*np.pi*f*k*(1+.0003*k*k)*t)*np.exp(-t*(1.1+.9*k)) for k,a in((1,1),(2,.32),(3,.12),(4,.05)))
    return x*np.minimum(1,t/.012)*np.minimum(1,(d-t)/.1)
def pad(ms,d):
    t=np.arange(int(d*SR))/SR; x=sum(np.sin(2*np.pi*hz(m)*(1+e)*t+rng.uniform(0,6)) for m in ms for e in(-.0012,.0012))
    return x*np.minimum(1,t/1.0)*np.minimum(1,(d-t)/1.0)/len(ms)
beat=60/84; bar=4*beat; mus=np.zeros((N,2))
P=[([57,60,64],45),([53,57,60],41),([48,52,55],48),([55,59,62],43)]   # Am F C G
b=0
while b*bar<36:
    ch,ba=P[b%4]; t0=b*bar
    add(mus,t0,pad(ch,min(bar+1,36-t0+.01)),.10)
    add(mus,t0,piano(ba),.30); add(mus,t0+2*beat,piano(ba+7,2),.12)
    ar=[ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+12,ch[0]+24,ch[2]+12,ch[1]+12,ch[2]+12]
    for k,m in enumerate(ar): add(mus,t0+k*beat/2+rng.uniform(0,.008),piano(m,2.2),(.17 if k%2==0 else .11),(-.3 if k%2 else .3))
    b+=1
def verb(x,d,wet):
    n=int(d*SR); L=1<<int(np.ceil(np.log2(len(x)+n))); o=x.copy()
    for c in(0,1):
        ir=rng.standard_normal(n)*np.exp(-6*np.arange(n)/n); ir=np.convolve(ir,np.ones(10)/10,'same'); ir/=np.sqrt((ir**2).sum())
        o[:,c]+=wet*np.fft.irfft(np.fft.rfft(x[:,c],L)*np.fft.rfft(ir,L),L)[:len(x)]
    return o
mus=verb(mus,1.8,.28); T=np.arange(N)/SR; mus*=(np.minimum(1,T/.8)*np.minimum(1,(36-T)/1.6))[:,None]
sfx=np.zeros((N,2))
def whoosh(d=.32):
    n=int(d*SR); x=rng.standard_normal(n); X=np.fft.rfft(x); f=np.fft.rfftfreq(n,1/SR); X*=np.exp(-((np.log2(np.maximum(f,1)/1400))**2)/1.1); x=np.fft.irfft(X,n); return x/abs(x).max()*np.sin(np.pi*np.linspace(0,1,n)**1.6)**2
def pop(f=420):
    t=np.arange(int(.22*SR))/SR; return np.sin(2*np.pi*(f*t+90*(1-np.exp(-t*45))/45*3))*np.exp(-t*24)*np.minimum(1,t/.003)
def bell(m,d=1.3):
    t=np.arange(int(d*SR))/SR; f=hz(m); return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*2.01*f*t)*np.exp(-t*4)+.12*np.sin(2*np.pi*3.9*f*t)*np.exp(-t*9))*np.exp(-t*4.2)*np.minimum(1,t/.004)
for t,m in((8.72,76),(10.72,79),(13.08,81)):            # 220 / 160 / 68: rising note
    add(sfx,t-.2,whoosh(),.16); add(sfx,t+.04,pop(),.30); add(sfx,t+.05,bell(m,.9),.12)
add(sfx,16.9,bell(76),.15); add(sfx,17.03,bell(83),.17)    # GOST check mark
add(sfx,31.75,whoosh(),.14); add(sfx,31.98,bell(81,.6),.17); add(sfx,32.12,bell(88,1.2),.17)   # WhatsApp
sfx=verb(sfx,.7,.15)
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
def smooth(x,s):
    k=int(s*SR); c=np.cumsum(np.pad(x,(k,k),'edge')); return (c[2*k:]-c[:-2*k])/(2*k)
e=smooth(abs(v).mean(1),.18); g=1-.35*np.clip(e/np.percentile(e,60),0,1)          # gentle ducking
mus*=10**((rms(v)-14-rms(mus))/20); mus*=g[:,None]
q=rms(v[int(31.1*SR):int(31.45*SR)]); print('voice %.1f  music %.1f  sfx peak %.1f  source level in pause %.1f dB'%(rms(v),rms(mus),20*np.log10(abs(sfx).max()),q))
for a,z in((15.55,15.78),(18.45,18.7),(31.15,31.4)): print(a,'pause %.1f'%rms(v[int(a*SR):int(z*SR)]))
mix=v+mus+sfx; mix=np.tanh(mix*.98/1.0*1.0) if abs(mix).max()>.95 else mix
w=wave.open(sys.argv[2],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-.98,.98)*32767).astype('<i2').tobytes())
