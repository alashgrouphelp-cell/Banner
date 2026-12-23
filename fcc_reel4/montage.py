"""python montage.py clips_dir out.mkv [from to] : beat-cut edit of the original 60 fps clips (131 bpm, zoom / spin / slide transitions)"""
import sys,subprocess as sp,cv2,numpy as np
D,O=sys.argv[1:3]; W,H,F=1080,1920,30; DUR=20.2; BT=60/131; D0=6.64
n0,n1=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (0,int(DUR*F))
b=lambda k:D0+k*BT
UHD={5172,5182,5184,5187,5188}               # shot at 30 fps: no slow motion
# start, clip, clip time, transition into the shot, zoom, zoom centre
SH=[(0,5181,1.7,'cut',1,0),(b(-11),5175,.1,'zin',1,0),(b(-9),5173,.2,'zout',1,0),(b(-7),5169,.6,'spinr',1,0),(b(-5),5189,.1,'zin',1,0),(b(-3),5171,3.2,'cut',1,0),(b(-1),5167,.6,'cut',1.1,0),
 (b(0),5177,2.2,'zin',1,0),(b(2),5174,1.6,'spinr',1,0),(b(3),5184,.3,'zin',1,0),(b(4),5186,.3,'cut',1,0),(b(5),5168,.4,'zin',1,0),(b(6),5181,3.3,'spinl',1,0),
 (b(8),5175,1.7,'zin',1,0),(b(9),5183,.6,'cut',1,0),(b(10),5180,.2,'zout',1,0),(b(11),5172,.8,'up',1,0),(b(12),5179,1.3,'zin',1,0),(b(13),5173,3.2,'cut',1,0),
 (b(14),5174,5.2,'spinr',1,0),(b(15),5169,1.7,'zin',1,0),(b(16),5188,.6,'left',1,0),(b(17),5171,8.3,'zin',1,0),(b(18),5182,.2,'cut',1,0),(b(19),5185,1.2,'spinl',1,0),
 (b(20),5170,.6,'zin',1,0),(b(21),5187,.4,'cut',1,0),(b(22),5177,4.9,'spinr',1,0),(b(23),5189,.9,'zout',1,0)]
class Src:                                  # sequential ffmpeg reader with exact bt709 colours
    def __init__(s,p,t):
        s.n=int(t*60)-1; s.f=None; s.p=sp.Popen(['ffmpeg','-v','error','-threads','2','-ss',f'{max(0,(s.n+.5)/60):.4f}','-i',p,'-vf','scale=in_color_matrix=bt709,format=bgr24','-f','rawvideo','-'],stdout=sp.PIPE)
    def at(s,t):
        while s.n<int(t*60+.01):
            q=s.p.stdout.read(W*H*3); s.n+=1
            if len(q)==W*H*3: s.f=np.frombuffer(q,np.uint8).reshape(H,W,3)
        return s.f
OUT,IN=.135,.30
def pose(t,i):                              # zoom, rotation (deg), dx, dy (fraction of the frame) at time t inside shot i
    a=SH[i][0]; e=SH[i+1][0] if i+1<len(SH) else DUR; t=min(max(t,a),e); z,r,x,y=SH[i][4]*(1+.05*(t-a)/max(e-a,.4)),0.,0.,0.
    k=max(0,1-(t-a)/IN)**3; m=SH[i][3]      # entering: fast, then settles
    if t>=a:
        if m=='zin': z*=1-.42*k
        if m=='zout': z*=1+1.1*k
        if m[:4]=='spin': r+=(-1 if m[4]=='r' else 1)*62*k; z*=1+.35*k
        if m=='up': y+=.8*k
        if m=='left': x+=.9*k
    if i+1<len(SH):                          # leaving: accelerates into the cut
        k=max(0,min(1,(t-e+OUT)/OUT))**2.4; m=SH[i+1][3]
        if m=='zin': z*=1+1.3*k
        if m=='zout': z*=1-.42*k
        if m[:4]=='spin': r+=(1 if m[4]=='r' else -1)*55*k; z*=1+.35*k
        if m=='up': y-=.8*k
        if m=='left': x-=.9*k
    return np.array([z,r,x,y])
def warp(f,p,c):
    z,r,x,y=p; cx,cy=c or (W/2,H/2); a=np.deg2rad(r); co,si=z*np.cos(a),z*np.sin(a)
    return cv2.warpAffine(f,np.float32([[co,-si,cx-co*cx+si*cy+x*W],[si,co,cy-si*cx-co*cy+y*H]]),(W,H),flags=cv2.INTER_LINEAR if abs(z-1)>.3 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
u=np.arange(256)/255.; s=u+.10*np.sin(2*np.pi*(u-.5))*.9*.5                       # cool, slightly faded film look
LUT=np.stack([np.clip(q,0,1)*255 for q in(s+.030*(1-u)**2+.004,s+.012*(1-u)**2+.004*u,s-.018*(1-u)-.006*u)],1).round().astype('u1').reshape(1,256,3)
def grade(f):
    g=cv2.cvtColor(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); return cv2.LUT(cv2.addWeighted(f,.84,g,.16,0),LUT)
rd={}
def frame(n):
    t=n/F+1e-6; i=max(k for k in range(len(SH)) if SH[k][0]<=t+.5/F); a,p,s0,_,_,c=SH[i]; d=max(0,t-a)
    st=s0+d if p in UHD else s0+.62*d+.26*(1-np.exp(-d/.10))              # speed ramp: rushes in, then slow motion
    if i not in rd:
        for r in rd.values(): r.p.kill()
        rd.clear(); rd[i]=Src(f'{D}/{p}.mkv',st)
    f=rd[i].at(st)
    f=grade(f); p0,p1=pose(t,i),pose(t+.6/F,i); m=max(abs(p1[0]/p0[0]-1)*900,abs(p1[1]-p0[1])*17,abs(p1[2]-p0[2])*W,abs(p1[3]-p0[3])*H)
    k=int(np.clip(m/9,1,26))
    if k==1: return warp(f,p0,c)
    q=np.zeros((H,W,3),np.uint16)
    for j in range(k): q+=warp(f,p0+(p1-p0)*j/(k-1),c)
    return (q//k).astype('u1')
w=sp.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset ultrafast -crf 10 -colorspace bt709 -color_primaries bt709 -color_trc bt709 {O}'.split(),stdin=sp.PIPE)
for n in range(n0,n1): w.stdin.write(np.ascontiguousarray(frame(n)).tobytes())
w.stdin.close(); r=w.wait(); [q.p.kill() for q in rd.values()]; sys.exit(r)
