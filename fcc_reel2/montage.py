"""python montage.py a.mkv(new video) b.mkv(previous factory video) out.mkv : edit with split screens and whip transitions"""
import sys,subprocess as sp,cv2,numpy as np
A,B,O=sys.argv[1:4]; W,H,F=1080,1920,30; T=30.6; caps={}
def src(key,path,t):                       # sequential reader (ffmpeg, exact bt709 colours), one per use
    n=int(round(t*F)); c=caps.get(key)
    if c is None:
        p=sp.Popen(['ffmpeg','-v','error','-threads','1','-ss',f'{max(0,(n-.5)/F):.4f}','-i',path,'-vf','scale=in_color_matrix=bt709,format=bgr24','-f','rawvideo','-'],stdout=sp.PIPE)
        c=caps[key]=[p,n-1,None]
    while c[1]<n:
        b=c[0].stdout.read(W*H*3); c[1]+=1
        if len(b)==W*H*3: c[2]=np.frombuffer(b,np.uint8).reshape(H,W,3)
    return c[2]
eo=lambda x:1-(1-min(1,max(0,x)))**3
def zoom(f,z,cy=.5):
    if z<=1.001: return f
    M=np.float32([[z,0,W/2*(1-z)],[0,z,H*cy*(1-z)]]); return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def cut(f,w,h,cy): y=int(np.clip(H*cy-h/2,0,H-h)); x=(W-w)//2; return f[y:y+h,x:x+w]
# plain shots: start, end, file, source start, zoom from/to (talking shots stay unzoomed)
SH=[(0,3.87,A,0,1,1),(3.87,5.22,B,6.6,1.0,1.08),(5.22,6.64,A,5.22,1,1),(6.64,8.6,A,6.70,1.0,1.10),
    (13.6,16.4,A,14.6,1.12,1.0),(18.6,20.25,A,19.95,1.0,1.08),(20.25,21.64,B,8.6,1.10,1.0),(21.64,30.7,A,21.67,1,1)]
def frame(t):
    if 8.6<=t<13.6:
        a=eo((t-9.66)/.4); b=eo((t-11.78)/.4); h1=int(round(1920-960*a-320*b)); h2=int(round(960*a-320*b)); h3=H-h1-h2
        o=np.full((H,W,3),255,np.uint8); y=0
        for k,(h,p,s,cy,t0) in enumerate(((h1,A,14.45,.55,8.6),(h2,B,11.5,.56,9.66),(h3,A,12.15,.50,11.78))):
            if h>8 and t>=t0-.02:
                f=src(f'p{k}',p,min(s+(t-t0)*(.9 if k==0 else .5 if k==1 else 1),{0:19.0,1:13.55,2:14.3}[k])); g=5 if k and h>12 else 0
                o[y+g:y+h]=cut(f,W,h-g,cy)
            y+=h
        return o
    if 16.4<=t<18.6:
        s=eo((t-17.28)/.35); w1=int(round(W-540*s)); L=src('l',A,19.15+(t-16.4)*.8); o=np.full((H,W,3),255,np.uint8); o[:,:w1]=cut(L,w1//2*2,H,.5)[:,:w1] if w1%2==0 else cut(L,w1-1,H,.5)[:,np.r_[0:w1-1,w1-2]]
        if w1<W-6: R=src('r',A,8.95+(t-17.28)*.9); o[:,w1+5:]=R[:,270:270+W-w1-5]
        return o
    for i,(a,b,p,s,z0,z1) in enumerate(SH):
        if a<=t<b: return zoom(src(f's{i}',p,min(s+t-a,28.45 if p==A else 35.9)),z0+(z1-z0)*(t-a)/(b-a))
CUTS=[(3.87,1),(5.22,-1),(6.64,1),(8.6,1),(13.6,-1),(16.4,1),(18.6,-1),(20.25,1),(21.64,-1)]
def whip(f,t):                              # directional blur + slide around each cut
    for c,d in CUTS:
        u=(t-c)/.13
        if -1<u<1:
            k=(1-abs(u))**1.5; n=int(260*k)|1
            if n>3: f=cv2.blur(cv2.copyMakeBorder(f,0,0,160,160,cv2.BORDER_REFLECT),(n,1))[:,160+int(np.sign(u or 1)*d*-120*k):][:,:W]
    return f
w=sp.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset ultrafast -crf 10 -colorspace bt709 -color_primaries bt709 -color_trc bt709 {O}'.split(),stdin=sp.PIPE)
for n in range(int(T*F)): w.stdin.write(np.ascontiguousarray(whip(frame(n/F),n/F)).tobytes())
w.stdin.close(); r=w.wait(); [c[0].kill() for c in caps.values()]; sys.exit(r)
