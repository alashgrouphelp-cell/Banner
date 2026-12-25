import subprocess,numpy as np,mido
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=48000; U="/root/.claude/uploads/a18f9fca-d157-5180-bf1d-813c24e97056/"; B="/tmp/claude-0/s/310570244126/scratchpad/kz/build/"
TOTAL=47.2
def run(*c): subprocess.run(["ffmpeg","-v","error","-y",*c],check=True)
def rd(p):
    _,x=wavfile.read(p);x=x.astype(np.float32)/32768;return x if x.ndim>1 else np.stack([x,x],1)
def wr(p,x): wavfile.write(p,SR,(np.clip(x,-1,1)*32767).astype(np.int16))
# ---- voice: cut only leading/trailing silence, every word stays
cuts=[("1e731e15-IMG_3418.mp4",.97,13.45,0),("bfe14167-IMG_3419.mov",1.05,22.30,12.48),("e94a3afd-IMG_3421.mov",.88,7.25,33.73)]
v=np.zeros((int(TOTAL*SR),2),np.float32)
for i,(f,a,b,t) in enumerate(cuts):
    p=f"{B}v{i}.wav"
    run("-i",U+f,"-vn","-af",f"atrim={a}:{b},asetpts=PTS-STARTPTS,aresample={SR},pan=mono|c0=.5*c0+.5*c1,highpass=f=85,afftdn=nr=8:nf=-62,agate=threshold=0.006:ratio=1.6:attack=4:release=180:range=0.4,equalizer=f=160:t=q:w=1:g=2,equalizer=f=380:t=q:w=1.2:g=-2.5,equalizer=f=3600:t=q:w=1:g=2,highshelf=f=9500:g=1.5,deesser=i=0.25,acompressor=threshold=-22dB:ratio=3:attack=8:release=140:makeup=2,loudnorm=I=-16:TP=-2:LRA=7,aresample={SR}","-ac","1","-c:a","pcm_s16le",p)
    x=rd(p);n=int(.015*SR);x[:n]*=np.linspace(0,1,n)[:,None];x[-n:]*=np.linspace(1,0,n)[:,None]
    s=int(t*SR);v[s:s+len(x)]+=x[:len(v)-s]
wr(B+"voice.wav",v)
# ---- music
BPM=114;TB=480;bar=4*60/BPM
m=mido.MidiFile(ticks_per_beat=TB);ev=[]
prog={0:0,1:48,2:11,3:33,4:45,5:9};ev+=[(0,mido.Message("program_change",channel=c,program=p)) for c,p in prog.items()]
def note(ch,n,beat,dur,vel):
    ev.append((int(beat*TB),mido.Message("note_on",channel=ch,note=n+(0 if ch==9 else 2),velocity=vel)));ev.append((int((beat+dur)*TB),mido.Message("note_off",channel=ch,note=n+(0 if ch==9 else 2))))
CH=[(50,[62,66,69]),(45,[61,64,69]),(47,[62,66,71]),(43,[62,67,71])]
for b in range(22):
    r,c=CH[b%4];o=b*4
    if b>=21: r,c=CH[0]
    end=b==21
    for n in c: note(1,n,o,8 if end else 4,min(40+2*b,60)); note(1,n+12,o,8 if end else 4,30)
    if end:
        for n in [38,50,62,66,69,74]: note(0,n,o,7,84)
        for k,n in enumerate([74,78,81,86,90]): note(5,n+0,o+k*.25,2,62)
        note(9,49,o,2,60);continue
    if b==19: note(9,49,o,2,54)
    pat=[0,2,1,2,0,2,1,2]
    for k,i in enumerate(pat): note(0,c[i]+(12 if k in(3,7) else 0),o+k*.5,.45,54+(10 if k%2==0 else 0))
    if b>=1:
        for k in range(4): note(4,c[k%3]+12,o+k+.5,.25,50)
    if b>=2:
        for k in (0,1.5,2.5): note(3,r-12,o+k,.9,74)
        for k in range(4): note(9,36,o+k,.2,84 if b>=6 else 62)
        for k in range(8): note(9,42,o+k*.5+.0,.1,34 if k%2==0 else 46)
    if b>=6:
        for k in (1,3): note(9,39,o+k,.2,54)
    if b%2==0:
        for k in range(4): note(9,83,o+k,.2,40)      # light jingle bells
    if b%4==3 or b in(0,):                                      # celesta-like sparkle
        for k,n in enumerate([c[0]+24,c[1]+24,c[2]+24]): note(5,n,o+2+k*.5,.8,42)
tr=mido.MidiTrack();m.tracks.append(tr);tr.append(mido.MetaMessage("set_tempo",tempo=mido.bpm2tempo(BPM)));last=0
for t,x in sorted(ev,key=lambda e:(e[0],e[1].type!="note_off")): tr.append(x.copy(time=t-last));last=t
m.save(B+"m.mid")
subprocess.run(["fluidsynth","-ni","-q","-g","0.6","-r",str(SR),"-F",B+"m_raw.wav","/usr/share/sounds/sf2/FluidR3_GM.sf2",B+"m.mid"],check=True)
run("-i",B+"m_raw.wav","-af","highpass=f=40,equalizer=f=2800:t=q:w=1:g=-3,acompressor=threshold=-20dB:ratio=2.5:attack=15:release=200,loudnorm=I=-18:TP=-2,aresample=48000","-c:a","pcm_s16le",B+"music.wav")
mu=np.zeros_like(v);x=rd(B+"music.wav")[:len(v)];mu[:len(x)]=x
env=np.abs(v).max(1);k=int(.02*SR);e=np.array([env[i:i+k].max() for i in range(0,len(env),k)])
g=np.zeros(len(e));s=0.
act=np.convolve(e>.02,np.ones(25),"same")>0
for i,a in enumerate(act):
    s+=((1. if a else 0.)-s)*(.18 if a else .035);g[i]=s
g=np.interp(np.arange(len(v)),np.arange(len(e))*k,g)
mu*=(10**((-5-10*g)/20))[:,None]
fo=int(1.2*SR);mu[-fo:]*=np.linspace(1,0,fo)[:,None]**1.5
# ---- sfx
rng=np.random.default_rng(3);fx=np.zeros_like(v)
def put(s,t,g):
    i=int(t*SR);s=s[:len(fx)-i];fx[i:i+len(s)]+=(s*g)[:,None]
def whoosh(d=.45):
    n=int(d*SR);w=rng.normal(size=n);w=sosfilt(butter(2,[350,3800],"band",fs=SR,output="sos"),w);u=np.linspace(0,1,n);return w*np.sin(np.pi*u**.7)**2*.5
def tick(f=1500,d=.05):
    t=np.arange(int(d*SR))/SR;return np.sin(2*np.pi*f*t)*np.exp(-t*90)
def chime(fs=(1174.7,1760,2349.3),d=1.1):
    t=np.arange(int(d*SR))/SR;return sum(np.sin(2*np.pi*f*t)*np.exp(-t*(4+i))*np.clip(t*400,0,1)/(i+1.3) for i,f in enumerate(fs))
def thump():
    t=np.arange(int(.35*SR))/SR;return np.sin(2*np.pi*(50*t+18*(1-np.exp(-t*22))/22*3))*np.exp(-t*11)
def pop(f=420):
    t=np.arange(int(.12*SR))/SR;return np.sin(2*np.pi*(f*t+900*t*t*4))*np.exp(-t*38)
for t in (2.1,4.05,7.0,8.4,10.9,12.4,17.7,33.7,40.0): put(whoosh(),t-.2,.10)
put(thump(),.12,.16);put(chime(),2.2,.05)
for i in range(8): put(tick(1000+50*i),4.45+i*.09,.045)
put(thump(),5.62,.22)
for i,t in enumerate((8.75,9.0,9.25)): put(pop(380+90*i),t,.10)
for i in range(8): put(tick(1100+60*i),11.02+i*.045,.05)
put(thump(),11.42,.32);put(chime(),11.44,.07)
for t in (17.78,19.6,22.42,25.7,30.6): put(pop(),t,.09)
for i in range(11): put(tick(1200+70*i),34.2+i*.08,.035)
put(pop(520),38.98,.11);put(thump(),40.75,.3);put(chime((1318.5,1661,1975,2637)),40.8,.08);put(pop(460),43.0,.12)
mix=v+mu+fx;wr(B+"premix.wav",mix/max(1,np.abs(mix).max()/.97));wr(B+"mu.wav",mu)
run("-i",B+"premix.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000","-c:a","pcm_s16le",B+"mix.wav")
def L(x): return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
i=slice(int(15*SR),int(30*SR));print("voice",L(v[i]),"music under voice",L(mu[i]),"sfx",L(fx[i]))
