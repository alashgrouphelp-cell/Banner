"""Professional edit of the "химчистка іздеп жүрсіз бе?" video, in the style of the references the
user sent (TikTok/Reels creator style):

  * hook: huge condensed caps (Oswald Bold) with a handwritten Kazakh script word laid over it,
    and a small clean line under it, all above the head;
  * captions: small clean white Inter SemiBold, key words in brand blue, no dark box or heavy
    shadow; above the head on talking shots, centred on B-roll;
  * picture: natural colour (no dark gradient), punch-in jump cuts on the talking parts (static,
    no zooming while she talks), a slow push-in and a blur-in on every B-roll shot;
  * sound: cleaned voice, brand music bed ducked under the voice, two soft whooshes and one hit.

usage: make_reel4.py source.mp4 music_source.mp4 fontsdir workdir out.mp4 [--sketch]
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np

SRC, MUSIC_SRC, FONTS, WORK, OUT = sys.argv[1:6]
SKETCH = "--sketch" in sys.argv
os.makedirs(WORK, exist_ok=True)
W, H, FPS, SR = 1080, 1920, 30, 48000
BLUE = "&H00F1973B&"


def run(cmd):
    subprocess.run(cmd, check=True)


DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC],
                           capture_output=True, text=True).stdout)
NFR = int(DUR * FPS)

# ---------------------------------------------------------------- picture
CUTS = [7.3167, 8.2167, 9.0167, 10.4, 12.25, 13.7667, 15.8333, 17.7333, 18.5333, 19.3167, 20.85,
        21.6167, 23.7333, 25.85, 27.65, 29.2]
# talking parts split for punch-in jump cuts: (start, zoom, centre y)
TALK = {0.0: (1.0, 960), 3.60: (1.12, 860), 29.2: (1.0, 960), 31.68: (1.12, 900)}
bounds = sorted(set([0.0, 3.60, 31.68] + CUTS + [DUR]))
segs = []
for a, b in zip(bounds, bounds[1:]):
    f0, f1 = round(a * FPS), min(NFR, round(b * FPS))
    if f1 - f0 < 2:
        continue
    talk = a < 7.3 or a >= 29.2
    segs.append((f0, f1, talk, TALK.get(a, (1.0, 960))))

seg_files = []
for k, (f0, f1, talk, (zm, cy)) in enumerate(segs):
    n = f1 - f0
    out = os.path.join(WORK, f"v{k:02d}.mp4")
    seg_files.append(out)
    if os.path.exists(out):
        continue
    base = (f"fps={FPS},trim=start_frame={f0}:end_frame={f1},setpts=PTS-STARTPTS,"
            f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6")
    if talk:
        ch = round(H / zm / 2) * 2
        cw = round(W / zm / 2) * 2
        top = int(min(max(cy - ch / 2, 0), H - ch))
        vf = base + f",crop={cw}:{ch}:(iw-{cw})/2:{top},scale={W}:{H}:flags=lanczos"
    else:
        z = f"1+0.06*on/{max(1, n - 1)}"
        vf = (base + f",scale=1620:2880,zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2'"
              f":d=1:s={W}x{H}:fps={FPS},gblur=sigma=14:enable='lt(n,2)',gblur=sigma=6:enable='eq(n,2)'")
    vf += ",eq=contrast=1.05:saturation=1.08:gamma=1.01,format=yuv420p"
    run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-an", "-vf", vf, "-r", str(FPS),
         "-c:v", "libx264", "-preset", "fast", "-crf", "14", out])

lst = os.path.join(WORK, "list.txt")
with open(lst, "w") as f:
    f.writelines(f"file '{os.path.abspath(p)}'\n" for p in seg_files)
raw = os.path.join(WORK, "raw.mp4")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", raw])


# ---------------------------------------------------------------- captions
def ts(x):
    h, r = divmod(max(0.0, x), 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


ev = []
# hook (0 - 3.60): script line, big condensed caps popping in word by word, small line under it
HK_END = 3.60
ev.append(f"Dialogue: 3,{ts(0.05)},{ts(HK_END)},Script,,0,0,0,,"
          f"{{\\an5\\pos(510,262)\\frz7\\fad(150,80)\\fscx80\\fscy80\\t(0,250,\\fscx100\\fscy100)}}Шымкенттен сапалы")
for w, a, x in (("ХИМИЯЛЫҚ", 1.30, None), ("ТАЗАЛАУ", 1.95, None)):
    pass
big = "{\\alpha&HFF&\\t(%d,%d,\\alpha&H00&)\\fscx70\\fscy70\\t(%d,%d,\\fscx106\\fscy106)\\t(%d,%d,\\fscx100\\fscy100)}"
t1, t2 = 0, int((1.95 - 1.30) * 1000)
ev.append(f"Dialogue: 2,{ts(1.30)},{ts(HK_END)},Big,,0,0,0,,{{\\an5\\pos(540,345)\\fad(0,80)}}"
          + big % (t1, t1 + 1, t1, t1 + 140, t1 + 140, t1 + 230) + "ХИМИЯЛЫҚ "
          + big % (t2, t2 + 1, t2, t2 + 140, t2 + 140, t2 + 230) + "ТАЗАЛАУ")
small = [("орталығын", 2.45), ("іздеп", 2.95), ("жүрсіз", 3.20), ("бе?", 3.40)]
parts = []
for i, (w, a) in enumerate(small):
    t0 = int((a - 2.45) * 1000)
    parts.append(w if i == 0 else f"{{\\alpha&HFF&\\t({t0},{t0 + 80},\\alpha&H00&)}}{w}")
ev.append(f"Dialogue: 2,{ts(2.45)},{ts(HK_END)},Cap,,0,0,0,,{{\\an5\\pos(540,452)\\fad(60,80)}}" + " ".join(parts))

# captions: (text, start, end); *word* = brand-blue key word
GROUPS = [
    ("*Kiimchistka* —", 3.64, 4.60),
    ("киімдеріңізге *сапалы* *күтім*", 4.60, 6.10),
    ("жасайтын орталық.", 6.10, 7.08),
    ("*Пальто,* *күртеше,* *костюм*", 7.14, 9.00),
    ("және ерекше күтімді", 9.00, 10.20),
    ("қажет ететін киімдерді", 10.20, 11.60),
    ("*арнайы* құралдар мен", 11.60, 12.90),
    ("*заманауи* жабдықтардың", 12.90, 14.40),
    ("көмегімен тазалаймыз.", 14.40, 15.56),
    ("*Күрделі* *дақтарды* кетіруге,", 15.56, 17.40),
    ("*түтілген* киімдердің", 17.40, 18.70),
    ("сыртқы көрінісін", 18.70, 19.80),
    ("*қалпына* *келтіруге* көмектесеміз.", 19.80, 21.30),
    ("Әр киімнің мата ерекшелігіне", 21.38, 23.30),
    ("қарай *жеке* тазалау", 23.30, 24.48),
    ("әдісін қолданамыз.", 24.48, 25.62),
    ("Біз үшін киімнің", 25.62, 26.92),
    ("*сапасы* мен *тазалығы*", 26.92, 28.12),
    ("өте маңызды.", 28.12, 28.80),
    ("Сүйікті киіміңізге", 28.92, 30.34),
    ("*екінші* *өмір* сыйлаңыз.", 30.34, 31.68),
    ("Мекенжайымыз:", 31.68, 32.34),
    ("Шымкент қаласы,", 32.34, 33.06),
    ("*Шаяхметов* *көшесі,* *3/2.*", 33.06, 34.90),
    ("Толық ақпарат алу үшін", 34.90, 36.38),
    ("төмендегі нөмірге *хабарласыңыз.*", 36.38, 38.06),
]


def pos_y(t):
    if t < 7.3:
        return 452      # above her head, indoor
    if t < 29.2:
        return 960      # centred on B-roll
    return 500 if t < 31.68 else 450   # above her head, outdoor (punched in after 31.68)


# keep every caption short: split groups into chunks of at most ~18 characters / 3 words,
# timing shared out by length
MAXC = 18
chunks = []
for text, a, b in GROUPS:
    ws = text.split()
    parts, cur = [], []
    for w in ws:
        trial = " ".join(cur + [w]).replace("*", "")
        if cur and (len(trial) > MAXC or len(cur) >= 3):
            parts.append(cur)
            cur = [w]
        else:
            cur.append(w)
    parts.append(cur)
    lens = [len(" ".join(p).replace("*", "")) + 1 for p in parts]
    t = a
    for p_, ln in zip(parts, lens):
        d = (b - a) * ln / sum(lens)
        chunks.append((" ".join(p_), t, t + d))
        t += d

for text, a, b in chunks:
    words = []
    for w in text.split():
        if w.startswith("*") and w.endswith("*"):
            words.append(f"{{\\1c&H00FFB45A&}}{w[1:-1]}{{\\1c&HFFFFFF&}}")
        else:
            words.append(w)
    y = pos_y((a + b) / 2)
    ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Cap,,0,0,0,,"
              f"{{\\an5\\move(540,{y + 14},540,{y},0,140)\\fad(110,60)}}" + " ".join(words))

# the number she points to at the end
ev.append(f"Dialogue: 1,{ts(36.40)},{ts(DUR)},Phone,,0,0,0,,{{\\an5\\pos(540,1290)\\fad(150,0)}}+7 702 000 5000")

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Big,KOsw,150,&H00FFFFFF&,&H00FFFFFF&,&H00000000&,&HB4000000&,0,0,0,0,100,100,0,0,1,0,2,5,0,0,0,1
Style: Script,KAnd,128,{BLUE},{BLUE},&H00FFFFFF&,&HB4000000&,0,0,0,0,100,100,0,0,1,2.5,0,5,0,0,0,1
Style: Cap,KInterSB,58,&H00FFFFFF&,&H00FFFFFF&,&H00000000&,&H96000000&,0,0,0,0,100,100,-0.5,0,1,0,2,5,0,0,0,1
Style: Phone,KInterSB,54,&H00472A0E&,&H00472A0E&,&H00FFFFFF&,&H00000000&,0,0,0,0,100,100,0,0,3,18,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"
ass_path = os.path.join(WORK, "captions.ass")
open(ass_path, "w").write(ass)

if SKETCH:
    from PIL import Image
    times = [0.6, 1.7, 3.2, 5.0, 9.5, 18.0, 30.0, 37.0]
    ims = []
    for i, t in enumerate(times):
        p = os.path.join(WORK, f"sk{i}.png")
        run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ss", f"{t}", "-frames:v", "1",
             "-vf", f"ass={ass_path}:fontsdir={FONTS}", p])
        ims.append(Image.open(p).resize((360, 640)))
    c = Image.new("RGB", (360 * 4 + 30, 640 * 2 + 10), "white")
    for i, im in enumerate(ims):
        c.paste(im, ((i % 4) * 370, (i // 4) * 650))
    c.save(OUT, quality=90)
    print("sketch", OUT)
    sys.exit()

# ---------------------------------------------------------------- sound
n_total = int(DUR * SR)


def extract(path, a=None, b=None):
    out = os.path.join(WORK, f"x{abs(hash((path, a, b)))}.wav")
    cmd = ["ffmpeg", "-v", "error", "-y"]
    if a is not None:
        cmd += ["-ss", f"{a}", "-to", f"{b}"]
    run(cmd + ["-i", path, "-vn", "-ac", "1", "-ar", str(SR), out])
    with wave.open(out) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def write(path, x):
    with wave.open(path, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def iir(x, a):
    from itertools import accumulate
    return np.fromiter(accumulate(x * (1 - a), lambda p, c: p * a + c), np.float32, len(x))


vraw = os.path.join(WORK, "voice_raw.wav")
run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-vn", "-ac", "1", "-ar", str(SR), "-af",
     "highpass=f=85,afftdn=nr=12:nf=-40:tn=1,lowpass=f=13000,"
     "acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=3,equalizer=f=3200:t=q:w=1.2:g=2", vraw])
with wave.open(vraw) as w:
    voice = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
voice = np.pad(voice, (0, max(0, n_total - len(voice))))[:n_total]
voice *= 0.55 / (np.percentile(np.abs(voice), 99.5) + 1e-9)

# brand music bed (first reel's soundtrack) extended with a crossfaded second take
m1 = extract(MUSIC_SRC, 21.55, 57.0)
m2 = extract(MUSIC_SRC, 26.0, 40.0)
xf = int(2.0 * SR)
cut = len(m1) - xf
ramp = np.linspace(0, 1, xf, dtype=np.float32)
music = np.concatenate([m1[:cut], m1[cut:] * (1 - ramp) + m2[:xf] * ramp, m2[xf:]])
music = np.pad(music, (0, max(0, n_total - len(music))))[:n_total]
fi, fo = int(0.4 * SR), int(1.5 * SR)
music[:fi] *= np.linspace(0, 1, fi)
music[-fo:] *= np.linspace(1, 0, fo)
music *= 0.42 / (np.percentile(np.abs(music), 99.5) + 1e-9)

rng = np.random.default_rng(11)


def whoosh(dur=0.5, gain=1.0):
    n = int(dur * SR)
    x = rng.standard_normal(n).astype(np.float32)
    tt = np.linspace(0, 1, n)
    x = x - iir(x, math.exp(-2 * math.pi * 300 / SR))
    lo = iir(x, math.exp(-2 * math.pi * 900 / SR))
    x = lo * (1 - tt) + x * tt
    e = np.sin(np.pi * tt) ** 2
    return (x * e * gain / (np.abs(x * e).max() + 1e-9)).astype(np.float32)


def hit(dur=0.9, gain=1.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = 50 + 70 * np.exp(-tt * 18)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5.0)
    return (x * gain / (np.abs(x).max() + 1e-9)).astype(np.float32)


sfx = np.zeros(n_total, np.float32)


def place(x, at):
    i = int(at * SR)
    j = min(n_total, i + len(x))
    sfx[i:j] += x[: j - i]


place(hit(0.9, 0.7), 1.30)                 # the big title lands
place(whoosh(0.55, 0.6), 7.3167 - 0.40)    # into the process
place(whoosh(0.55, 0.6), 29.2 - 0.40)      # back to her outside

venv = iir(np.abs(voice), math.exp(-2 * math.pi * 4 / SR))
duck = 1 - 0.6 * np.clip(venv / (venv.max() * 0.25 + 1e-9), 0, 1)
mix = voice + music * duck + 0.2 * sfx
mix *= 0.89 / (np.abs(mix).max() + 1e-9)
mix_path = os.path.join(WORK, "mix.wav")
write(mix_path, mix)

run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", mix_path,
     "-vf", f"ass={ass_path}:fontsdir={FONTS}", "-r", str(FPS),
     "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p",
     "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
     "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT])
print(f"done {OUT} {DUR:.2f}s")
