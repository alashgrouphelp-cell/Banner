import subprocess,os,re
from concurrent.futures import ThreadPoolExecutor
U="/root/.claude/uploads/a18f9fca-d157-5180-bf1d-813c24e97056/";g=dict(re.findall(r'(G1\d)="(.*)"',open("../ss/grade.sh").read()))
A,C=U+"1e731e15-IMG_3418.mp4",U+"e94a3afd-IMG_3421.mov"
GB="eq=contrast=1.05:saturation=.94:gamma=1.02,colorbalance=bs=.015:bh=.01,vignette=PI/8"
# start, source, src offset (s), x focus, zoom from/to, grade, transition into it (frames)
DN="hqdn3d=1.5:1.2:3:3,";GA=DN+g["G17"];GC=DN+g["G14"]
S=[(0,A,.97,.5,1,1.05,GA,0),(2.15,A,3.12,.5,1.12,1.17,GA,0),(4.05,A,5.02,.5,1,1.05,GA,0),
(7.05,"sign_5311282",4,.62,1,1.06,GB,6),(8.33,A,9.30,.5,1.02,1.06,GA,6),(10.88,A,11.85,.5,1.14,1.19,GA,0),
(12.35,"site_4457697",9,.43,1.07,1,GB,8),(14,"crane_7168640",5,.67,1,1.07,GB,6),(15.7,"site_2938859",5,.5,1.07,1,GB,6),
(17.6,"pto_4928375",5,.45,1,1.06,GB,6),(19.5,"eng_7817159",10,.5,1.06,1,GB,6),(20.8,"docs_4457865",4,.65,1,1.06,GB,6),
(22.35,"meet_5582830",5,.5,1.06,1,GB,6),(24.1,"pto_5582828",8,.5,1,1.07,GB,6),(25.6,"meet_7735499",4,.6,1.06,1,GB,6),
(26.65,"meet_8725782",6,.5,1,1.05,GB,6),(27.55,"eng_8963675",4,.28,1,1.05,GB,6),(29,"eng_8964792",5.5,.5,1.06,1,GB,6),
(30.5,"eng_8964379",3,.44,1,1.06,GB,6),(32.1,"crane_3820873",8,.31,1,1.07,GB,6),(33.55,C,.70,.5,1,1.07,GC,8),(38.36,C,5.51,.5,1.1,1.14,GC,0)]
END=47.2;F=30;fr=[round(s[0]*F) for s in S]+[round(END*F)]
def mk(i):
    t,src,o,x,z0,z1,gr,tr=S[i];n=fr[i+1]-fr[i]+(S[i+1][7] if i+1<len(S) else 0)
    p=src if "/" in src else next(q for q in(f"../ss/br/U_{src}.mp4",f"../ss/br/{src}.mp4") if os.path.exists(q))
    vf=(f"fps={F},scale=1620:2880:force_original_aspect_ratio=increase:flags=lanczos,crop=1620:2880:(iw-1620)*{x}:(ih-2880)/2,setsar=1,"
        f"zoompan=z='{z0}+({z1-z0})*on/{n}':x='iw/2-iw/zoom/2':y='(ih-ih/zoom)*{.32 if '/' in src else .5}':d=1:s=1080x1920:fps={F},{gr},tpad=stop_mode=clone:stop=-1,trim=end_frame={n},setpts=N/{F}/TB,format=yuv420p")
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(o),"-i",p,"-t",str(n/F+.01),"-an","-vf",vf,"-r","30","-c:v","libx264","-preset","veryfast","-crf","12",f"build/s{i:02}.mp4"],check=True)
import sys
todo=range(len(S)) if len(sys.argv)<2 else [int(a) for a in sys.argv[1:] if a!="-"]
with ThreadPoolExecutor(4) as e: list(e.map(mk,todo))
inp=[];fc=[f"[{i}:v]fps={F},settb=1/{F}[n{i}]" for i in range(len(S))];last="n0"
for i in range(len(S)): inp+=["-i",f"build/s{i:02}.mp4"]
for i in range(1,len(S)):
    tr=S[i][7]
    fc.append(f"[{last}][n{i}]"+(f"xfade=transition=fade:duration={tr/F}:offset={fr[i]/F}" if tr else "concat=n=2:v=1:a=0")+f",fps={F},settb=1/{F}[c{i}]");last=f"c{i}"
k=len(S)
fc+= [f"[{k}:v]format=rgba[ov];[{last}][ov]overlay=format=auto,format=yuv420p[v]"]
subprocess.run(["ffmpeg","-v","error","-y",*inp,"-framerate","30","-i","fr/%05d.png","-i","build/mix.wav","-filter_complex",";".join(fc),"-map","[v]","-map",f"{k+1}:a","-t",str(END),"-c:v","libx264","-preset","medium","-crf","17","-profile:v","high","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","256k","-movflags","+faststart","final.mp4"],check=True)
