"""«Ешкім білмейді, бірақ мен…» interview Reel: question + answer per person, hard cuts, hook text on the first clip.

usage: make_interview.py clips_dir font_dir workdir out.mp4 [stills_dir]
stills_dir may hold one reveal picture per clip, named by clip number (5161.jpg ...). With a picture the clip is
cut right after the answer and the picture follows; without one the reaction to camera is kept.
font_dir: "files" of the npm package @fontsource-variable/roboto-flex
"""
import glob
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

CLIPS, FONTS, WORK, OUT = sys.argv[1:5]
STILLS = sys.argv[5] if len(sys.argv) > 5 else None
os.makedirs(WORK, exist_ok=True)
W, H, FPS = 1080, 1920, 30
HOOK = "Ешкім білмейді,<br>бірақ мен..."

# clip, start, end of answer, end with reaction, zoom, crop centre x / y (fractions of the frame)
SHOTS = [
    ("5161", 0.25, 3.25, 4.60, 1.36, 0.56, 0.47),
    ("5178", 0.25, 4.00, 5.30, 1.14, 0.47, 0.46),
    ("5176", 0.00, 3.60, 4.90, 1.55, 0.50, 0.52),
    ("5162", 0.10, 2.60, 4.95, 1.45, 0.485, 0.49),
    ("5166", 0.45, 5.80, 7.20, 1.62, 0.47, 0.51),
]
STILL_DUR, LAST_STILL_DUR = 2.1, 3.5


def run(cmd):
    subprocess.run(cmd, check=True)


def find(pattern):
    hits = glob.glob(pattern)
    return hits[0] if hits else None


def hook_png(path):
    faces = "".join(
        f"@font-face{{font-family:RF;src:url('file://{os.path.abspath(FONTS)}/roboto-flex-{s}-full-normal.woff2');"
        f"font-weight:100 1000;font-stretch:25% 151%;unicode-range:{r}}}"
        for s, r in [("latin", "U+0000-00FF"), ("cyrillic", "U+0400-045F,U+0490-0491,U+04B0-04B1"),
                     ("cyrillic-ext", "U+0460-048F,U+0492-04AF,U+04B2-052F")])
    html = os.path.join(WORK, "hook.html")
    with open(html, "w") as f:
        f.write(f"""<meta charset=utf-8><style>{faces}
body{{margin:0;width:{W}px;height:{H}px;background:transparent;text-align:center;padding-top:300px;box-sizing:border-box}}
span{{font:1000 60px/1.42 RF;font-stretch:151%;color:#000;background:#fff;padding:6px 26px 10px;border-radius:16px;
-webkit-box-decoration-break:clone}}</style><span>{HOOK}</span>""")
    js = ("const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
          f"const p=await b.newPage({{viewport:{{width:{W},height:{H}}}}});await p.goto('file://{os.path.abspath(html)}');"
          "await p.evaluate(()=>document.fonts.ready);"
          f"await p.screenshot({{path:'{path}',omitBackground:true}});await b.close()}})()")
    run(["node", "-e", js])


ENC = ["-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
       "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]


def clip(i, shot):
    n, s, e_ans, e_react, z, cx, cy = shot
    src = find(os.path.join(CLIPS, f"*{n}.mov"))
    dur = round(((e_ans if STILLS and find(os.path.join(STILLS, f"{n}.*")) else e_react) - s) * FPS) / FPS
    vf = (f"fps={FPS},crop=iw/{z}:ih/{z}:iw*{cx}-ow/2:ih*{cy}-oh/2,scale={W}:{H}:flags=lanczos,"
          "unsharp=5:5:0.5,eq=contrast=1.03:saturation=1.04,setsar=1,format=yuv420p")
    af = (f"highpass=f=90,afftdn=nr=10:nf=-32,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000,"
          f"afade=t=in:d=0.02,afade=t=out:st={dur - 0.04}:d=0.04,apad")
    out = os.path.join(WORK, f"{i}_a.mov")
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-i", src]
    if i == 0:
        cmd += ["-i", os.path.join(WORK, "hook.png"), "-filter_complex", f"[0:v]{vf}[v];[v][1:v]overlay[o]", "-map", "[o]"]
    else:
        cmd += ["-vf", vf, "-map", "0:v:0"]
    run(cmd + ["-map", "0:a:0", "-af", af, "-t", str(dur)] + ENC + [out])
    return out


def still(i, n):
    src = STILLS and find(os.path.join(STILLS, f"{n}.*"))
    if not src:
        return None
    out = os.path.join(WORK, f"{i}_b.mov")
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", src, "-f", "lavfi", "-i",
         "anullsrc=r=48000:cl=stereo", "-vf",
         f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1", "-t",
         str(LAST_STILL_DUR if i == len(SHOTS) - 1 else STILL_DUR)] + ENC + [out])
    return out


hook_png(os.path.join(WORK, "hook.png"))
with ThreadPoolExecutor(2) as ex:
    clips = list(ex.map(lambda a: clip(*a), enumerate(SHOTS)))
parts = [p for i, c in enumerate(clips) for p in (c, still(i, SHOTS[i][0])) if p]
with open(os.path.join(WORK, "list.txt"), "w") as f:
    f.writelines(f"file '{os.path.abspath(p)}'\n" for p in parts)
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(WORK, "list.txt"), "-c:v", "copy",
     "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT])
