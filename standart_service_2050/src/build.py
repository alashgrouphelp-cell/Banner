import subprocess,os,re
from concurrent.futures import ThreadPoolExecutor
U="/root/.claude/uploads/a18f9fca-d157-5180-bf1d-813c24e97056/";g=dict(re.findall(r'(G1\d)="(.*)"',open("grade.sh").read()))
A,C=U+"2cd6e814-IMG_3414.mp4",U+"77b02ff1-IMG_3417.mov"
GB="eq=contrast=1.05:saturation=.94:gamma=1.02,colorbalance=bs=.015:bh=.01,vignette=PI/8"
# start, source, src offset (s), x focus, zoom from/to, grade, transition into it (frames)
S=[(0,A,.98,.5,1,1.05,g["G14"],0),(2.2,A,3.18,.47,1.13,1.17,g["G14"],0),
(4.5,"sign_5311282",1,.62,1.06,1,GB,6),(5.4,A,6.38,.5,1,1.05,g["G14"],6),(8.45,A,9.43,.47,1.12,1.19,g["G14"],0),
(13.3,"site_4457697",2,.43,1,1.07,GB,8),(15.4,"crane_6749379",3,.62,1.07,1,GB,6),(17.3,"site_12935502",3,.62,1,1.06,GB,6),
(18.95,"pto_5582828",4,.5,1,1.07,GB,6),(20.87,"eng_7817159",8,.5,1.06,1,GB,6),(22.25,"docs_8293506",4,.5,1,1.07,GB,6),
(24.12,"meet_8725782",4,.5,1,1.06,GB,6),(25.25,"docs_7817202",3,.5,1.06,1,GB,6),(26.8,"meet_7792295",5,.6,1,1.06,GB,6),
(28.35,"meet_6285685",6,.42,1.05,1,GB,6),(29.4,"eng_8964379",3,.44,1,1.06,GB,6),(30.88,"eng_8964772",3,.53,1.3,1.22,GB,6),
(32.45,"crane_7317047",6,.5,1,1.08,GB,6),(34.15,C,.41,.5,1,1.10,g["G17"],8)]
END=45.2;F=30;fr=[round(s[0]*F) for s in S]+[round(END*F)]
def mk(i):
    t,src,o,x,z0,z1,gr,tr=S[i];n=fr[i+1]-fr[i]+(S[i+1][7] if i+1<len(S) else 0)
    p=src if "/" in src else next(q for q in(f"br/U_{src}.mp4",f"br/{src}.mp4") if os.path.exists(q))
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
