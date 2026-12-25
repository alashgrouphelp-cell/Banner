"""Second dry-cleaning video ("Көп адамның пальтосы дәл осылай түтіліп..."), edited a little
differently from reel 4 but on the same rules the user set:

  * the picture stays exactly as shot (resolution, frame timing, colour; no zoom, no filters),
    only a 2-frame blur-in on each process cut;
  * no added music, the original sound stays; four short sounds only where text appears;
  * hook: left-aligned editorial stack over the coat (below her face): handwritten line,
    huge condensed caps, the key word on a brand-blue box, a small line under it;
  * captions: short (max ~3 words) plain white Inter, never over the face;
  * address card when she says the address.

usage: make_reel5.py source.mp4 fontsdir workdir out.mp4 [--sketch out.jpg]
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np

SRC, FONTS, WORK, OUT = sys.argv[1:5]
SKETCH = sys.argv[sys.argv.index("--sketch") + 1] if "--sketch" in sys.argv else None
os.makedirs(WORK, exist_ok=True)
W, H, SR = 1080, 1920, 48000
BLUE = "&H00F1973B&"


def run(cmd):
    subprocess.run(cmd, check=True)


DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC],
                           capture_output=True, text=True).stdout)
CUTS = [4.50, 7.1167, 9.2667, 10.5833, 12.2333, 14.2167, 16.0833, 16.7833, 17.90, 19.0333, 22.75]
BROLL = (4.50, 22.75)


def ts(x):
    h, r = divmod(max(0.0, x), 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


ev = []
# ---------------------------------------------------------------- hook (0 - 4.24), left aligned
X = 92
HK = 4.24
pop = "{\\alpha&HFF&\\t(%d,%d,\\alpha&H00&)\\fscx75\\fscy75\\t(%d,%d,\\fscx104\\fscy104)\\t(%d,%d,\\fscx100\\fscy100)}"


def popin(at, start):
    t0 = int((at - start) * 1000)
    return pop % (t0, t0 + 1, t0, t0 + 130, t0 + 130, t0 + 220)


# same look as reel 4's hook (script + big condensed white + small line, centred), placed over
# the coat so it never covers her face
ev.append(f"Dialogue: 3,{ts(0.02)},{ts(HK)},Script,,0,0,0,,"
          f"{{\\an5\\pos(530,1045)\\frz7\\fad(150,80)\\fscx80\\fscy80\\t(0,250,\\fscx100\\fscy100)}}Көп адамның пальтосы")
ev.append(f"Dialogue: 2,{ts(1.14)},{ts(HK)},Big,,0,0,0,,{{\\an5\\pos(540,1150)\\fad(0,80)}}" + popin(1.14, 1.14) + "ДӘЛ "
          + popin(1.66, 1.14) + "ОСЫЛАЙ")
ev.append(f"Dialogue: 2,{ts(2.10)},{ts(HK)},Big,,0,0,0,,{{\\an5\\pos(540,1300)\\fad(0,80)}}" + popin(2.10, 2.10) + "ТҮТІЛІП,")
small = [("киюге", 2.54), ("жарамсыз", 3.08), ("болып", 3.64), ("қалады.", 3.90)]
parts = [w if i == 0 else f"{{\\alpha&HFF&\\t({int((a - 2.54) * 1000)},{int((a - 2.54) * 1000) + 80},\\alpha&H00&)}}{w}"
         for i, (w, a) in enumerate(small)]
ev.append(f"Dialogue: 2,{ts(2.54)},{ts(HK)},Small,,0,0,0,,{{\\an5\\pos(540,1425)\\fad(60,80)}}" + " ".join(parts))

# ---------------------------------------------------------------- captions (short, white)
CAPS = [
    ("Kiimchistka", 4.28, 5.16),
    ("химиялық тазалау", 5.16, 6.14),
    ("орталығында", 6.14, 6.78),
    ("пальтоңыз", 6.78, 7.50),
    ("арнайы аппаратпен", 7.50, 8.40),
    ("түтіктерінен", 8.40, 9.14),
    ("тазартылып,", 9.14, 9.80),
    ("кәсіби үтікпен", 9.80, 10.74),
    ("үтіктеледі.", 10.74, 11.42),
    ("Осылайша", 11.46, 12.22),
    ("киіміңіздің", 12.22, 12.90),
    ("бастапқы көрінісін", 12.90, 13.92),
    ("қалпына келтіруге", 13.92, 14.94),
    ("көмектесеміз.", 14.94, 15.60),
    ("Сонымен қатар", 15.60, 16.72),
    ("күртеше, костюм", 16.72, 18.26),
    ("және ерекше", 18.26, 19.04),
    ("күтімді қажет ететін", 19.04, 20.28),
    ("киімдерді де", 20.28, 21.04),
    ("кәсіби түрде", 21.04, 21.76),
    ("тазалаймыз.", 21.76, 22.50),
    ("Әр киімге", 22.54, 23.62),
    ("жеке күтім,", 23.62, 24.30),
    ("сапалы әрі", 24.40, 25.18),
    ("қауіпсіз тазалау.", 25.18, 26.16),
    ("Келіңіздер,", 26.18, 26.90),
    ("біз сіздерді", 26.90, 27.54),
    ("Шымкент қаласы,", 27.54, 28.34),
    ("Шаяхметов 3/2", 28.34, 29.84),
    ("мекенжайында", 29.84, 30.38),
    ("күтетін боламыз.", 30.38, 31.14),
]


def pos_y(t):
    if BROLL[0] <= t < BROLL[1]:
        return 1150     # process shots
    if t >= BROLL[1]:
        return 540      # above her head outside
    return 1150         # 4.28-4.50, still on the indoor shot


for text, a, b in CAPS:
    y = pos_y((a + b) / 2)
    ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\an5\\move(540,{y + 12},540,{y},0,130)\\fad(100,50)}}{text}")

# address card while she says it
ev.append(f"Dialogue: 1,{ts(27.54)},{ts(DUR)},Addr,,0,0,0,,{{\\an5\\pos(540,1250)\\fad(160,0)}}Шымкент, Шаяхметов 3/2")

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Big,KOsw,150,&H00FFFFFF&,&H00FFFFFF&,&H00000000&,&HB4000000&,0,0,0,0,100,100,0,0,1,0,2,5,0,0,0,1
Style: BigBox,KOsw,170,&H00FFFFFF&,&H00FFFFFF&,{BLUE},&H00000000&,0,0,0,0,100,100,0,0,3,16,0,4,0,0,0,1
Style: Script,KAnd,128,{BLUE},{BLUE},&H00FFFFFF&,&HB4000000&,0,0,0,0,100,100,0,0,1,2.5,0,5,0,0,0,1
Style: Small,KInterSB,52,&H00FFFFFF&,&H00FFFFFF&,&H00000000&,&H96000000&,0,0,0,0,100,100,-0.5,0,1,0,2,5,0,0,0,1
Style: Cap,KInterSB,58,&H00FFFFFF&,&H00FFFFFF&,&H00000000&,&H96000000&,0,0,0,0,100,100,-0.5,0,1,0,2,5,0,0,0,1
Style: Addr,KInterSB,52,&H00472A0E&,&H00472A0E&,&H00FFFFFF&,&H00000000&,0,0,0,0,100,100,0,0,3,18,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"
ass_path = os.path.join(WORK, "captions.ass")
open(ass_path, "w").write(ass)

# 2-frame blur-in on each process cut (picture otherwise untouched)
blur = "+".join(f"between(t,{c:.3f},{c + 0.06:.3f})" for c in CUTS)
vf = f"gblur=sigma=12:enable='{blur}',ass={ass_path}:fontsdir={FONTS}"

if SKETCH:
    from PIL import Image
    times = [0.5, 1.8, 2.8, 3.9, 6.0, 13.0, 25.0, 29.0]
    ims = []
    for i, t in enumerate(times):
        p = os.path.join(WORK, f"sk{i}.png")
        run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-ss", f"{t}", "-frames:v", "1", "-vf", vf, p])
        ims.append(Image.open(p).resize((360, 640)))
    c = Image.new("RGB", (360 * 4 + 30, 640 * 2 + 10), "white")
    for i, im in enumerate(ims):
        c.paste(im, ((i % 4) * 370, (i // 4) * 650))
    c.save(SKETCH, quality=90)
    print("sketch", SKETCH)
    sys.exit()

# ---------------------------------------------------------------- four sounds on text
rng = np.random.default_rng(9)
n = int(DUR * SR)


def iir(x, a):
    from itertools import accumulate
    return np.fromiter(accumulate(x * (1 - a), lambda p, c: p * a + c), np.float32, len(x))


def swish(dur=0.35):
    k = int(dur * SR)
    x = rng.standard_normal(k).astype(np.float32)
    tt = np.linspace(0, 1, k)
    x = x - iir(x, math.exp(-2 * math.pi * 500 / SR))
    lo = iir(x, math.exp(-2 * math.pi * 1500 / SR))
    x = lo * (1 - tt) + x * tt
    e = np.sin(np.pi * tt) ** 2
    return x * e / (np.abs(x * e).max() + 1e-9)


def hit(dur=0.7):
    tt = np.arange(int(dur * SR)) / SR
    f = 55 + 80 * np.exp(-tt * 20)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 6) + rng.standard_normal(len(tt)) * np.exp(-tt * 70) * 0.3
    return x / np.abs(x).max()


def pop_s(f0=900, dur=0.12):
    tt = np.arange(int(dur * SR)) / SR
    x = np.sin(2 * np.pi * (f0 + 600 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 35)
    return x / np.abs(x).max()


def ding(dur=0.9):
    tt = np.arange(int(dur * SR)) / SR
    x = (np.sin(2 * np.pi * 1318.5 * tt) + 0.5 * np.sin(2 * np.pi * 1975.5 * tt)) * np.exp(-tt * 5)
    return x / np.abs(x).max()


sfx = np.zeros(n, np.float32)


def place(x, at, g):
    i = int(at * SR)
    j = min(n, i + len(x))
    sfx[i:j] += (x[: j - i] * g).astype(np.float32)


place(swish(), 0.0, 0.35)    # handwritten line
place(pop_s(), 1.14, 0.30)   # ДӘЛ ОСЫЛАЙ
place(hit(), 2.10, 0.55)     # ТҮТІЛІП on the blue box
place(ding(), 27.54, 0.25)   # address card

sfx_path = os.path.join(WORK, "sfx.wav")
with wave.open(sfx_path, "w") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(sfx, -1, 1) * 32767).astype(np.int16).tobytes())

run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-i", sfx_path,
     "-filter_complex",
     f"[0:v]{vf}[v];[0:a]aresample={SR}[a0];[1:a]aformat=channel_layouts=stereo[a1];"
     f"[a0][a1]amix=inputs=2:duration=first:normalize=0[a]",
     "-map", "[v]", "-map", "[a]", "-fps_mode", "passthrough",
     "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p",
     "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", OUT])
print("done", OUT)
