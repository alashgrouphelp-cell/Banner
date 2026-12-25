"""Second dry-cleaning video, edited in the style of the user's reference (kinetic text):
one font everywhere (Montserrat Bold with the rounded д / л / й forms of the reference),
words pop in one by one as she says them, some second words drop lower, key words in
brand blue, one blue handwritten word under the hook, a grey-to-white letter reveal on
a few lines. Picture untouched (no zoom, no filters), no music, four sounds on text.

usage: make_reel6.py source.mp4 fontsdir workdir out.mp4 [--sketch out.jpg]
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import ImageFont

SRC, FONTS, WORK, OUT = sys.argv[1:5]
SKETCH = sys.argv[sys.argv.index("--sketch") + 1] if "--sketch" in sys.argv else None
os.makedirs(WORK, exist_ok=True)
W, H, SR = 1080, 1920, 48000
BLUE = "&H00F1973B&"
LBLUE = "&H00FFB65E&"   # lighter brand blue for text on dark shots
GREY = "&H00A8A8A8&"


def run(cmd):
    subprocess.run(cmd, check=True)


DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC],
                           capture_output=True, text=True).stdout)
CUTS = [4.50, 7.1167, 9.2667, 10.5833, 12.2333, 14.2167, 16.0833, 16.7833, 17.90, 19.0333, 22.75]
BROLL = (4.50, 22.75)
KMB = os.path.join(FONTS, "KMB.ttf")
K = 0.64            # libass size -> PIL px (Montserrat win metrics)
_fc = {}


def width(text, size):
    if size not in _fc:
        _fc[size] = ImageFont.truetype(KMB, max(1, round(size * K)))
    return _fc[size].getlength(text)


def ts(x):
    h, r = divmod(max(0.0, x), 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


ev = []
POP = ("{{\\an5\\move({x},{y1},{x},{y},0,120)\\alpha&HFF&\\t(0,70,\\alpha&H00&)"
       "\\fscx72\\fscy72\\t(0,120,\\fscx106\\fscy106)\\t(120,200,\\fscx100\\fscy100)\\fad(0,70)}}")


def line(words, end, y, size=84, drop=False, layer=2):
    """words: [(text, start)]; '*' prefix = blue. Words pop in one by one, centred as a line.
    drop: the last word sits lower and to the right (reference look)."""
    texts = [w.lstrip("*") for w, _ in words]
    sp = width(" ", size) * 1.1
    ws = [width(t, size) for t in texts]
    if drop and len(words) > 1:
        # last word follows right after the previous one, dropped by about half a line
        total = sum(ws) + sp * (len(ws) - 1)
        x, xs = (W - total) / 2, []
        for i, w in enumerate(ws):
            last = i == len(ws) - 1
            xs.append((x + w / 2, y + (size * 0.30 if last else -size * 0.18)))
            x += w + sp
    else:
        total = sum(ws) + sp * (len(ws) - 1)
        x, xs = (W - total) / 2, []
        for w in ws:
            xs.append((x + w / 2, y))
            x += w + sp
    for (w, a), (cx, cy) in zip(words, xs):
        col = f"\\c{LBLUE}" if w.startswith("*") else ""
        tag = POP.format(x=round(cx), y=round(cy), y1=round(cy) + 14)
        ev.append(f"Dialogue: {layer},{ts(a)},{ts(end)},Cap,,0,0,0,,{tag}{{\\fs{size}{col}}}{w.lstrip('*')}")


def cline(words, end, y, size):
    """centred line whose words fade in one by one in place (layout never shifts)."""
    a0 = words[0][1]
    parts = [w if i == 0 else f"{{\\alpha&HFF&\\t({int((t - a0) * 1000)},{int((t - a0) * 1000) + 90},\\alpha&H00&)}}{w}"
             for i, (w, t) in enumerate(words)]
    ev.append(f"Dialogue: 2,{ts(a0)},{ts(end)},Cap,,0,0,0,,{{\\an5\\move(540,{y + 10},540,{y},0,140)\\fs{size}\\fad(90,70)}}"
              + " ".join(parts))


def reveal(text, a, b, end, y, size=78):
    """grey letters fill to white left to right between a and b (reference 'қалай бояймыз?')."""
    letters = list(text)
    cs = max(1, round((b - a) * 100 / max(1, len(letters))))
    k = "".join(f"{{\\kf{cs}}}{c}" for c in letters)
    ev.append(f"Dialogue: 2,{ts(a)},{ts(end)},Rev,,0,0,0,,{{\\an5\\pos(540,{y})\\fs{size}\\fad(90,70)}}{k}")


# ---------------------------------------------------------------- hook: centred stack like the reference
# small line on top, huge condensed word(s), handwritten word tucked under the big word, small line below.
# Over the coat, under her face.
HK = 2.52   # the hook holds three rows; "киюге жарамсыз болып қалады." follows as captions
ev.append(f"Dialogue: 3,{ts(0.0)},{ts(HK)},Big,,0,0,0,,{{\\an5\\move(540,1082,540,1070,0,140)\\fs120\\c&HFFFFFF&\\fad(90,70)}}"
          f"КӨП {{\\alpha&HFF&\\t(220,300,\\alpha&H00&)}}АДАМНЫҢ {{\\alpha&HFF&\\t(660,740,\\alpha&H00&)}}ПАЛЬТОСЫ")
ev.append(f"Dialogue: 3,{ts(1.14)},{ts(HK)},Big,,0,0,0,,{{\\an5\\pos(540,1205)\\fad(0,70)}}"
          f"{{\\alpha&HFF&\\t(0,60,\\alpha&H00&)\\fscx70\\fscy70\\t(0,130,\\fscx104\\fscy104)\\t(130,220,\\fscx100\\fscy100)}}ДӘЛ "
          f"{{\\alpha&HFF&\\t(520,580,\\alpha&H00&)}}ОСЫЛАЙ")
ev.append(f"Dialogue: 4,{ts(2.10)},{ts(HK)},Script,,0,0,0,,"
          f"{{\\an5\\pos(650,1277)\\frz5\\alpha&HFF&\\t(0,90,\\alpha&H00&)\\fscx80\\fscy80\\t(0,180,\\fscx100\\fscy100)\\fad(0,70)}}түтіліп,")

# ---------------------------------------------------------------- captions
L = [  # (words with start times, end, drop)
    ([("киюге", 2.54), ("жарамсыз", 3.08)], 3.62, True),
    ([("болып", 3.64), ("қалады.", 3.90)], 4.26, False),
    ([("*Kiimchistka", 4.28)], 5.14, False),
    ([("химиялық", 5.16), ("тазалау", 5.72)], 6.12, True),
    ([("орталығында", 6.14)], 6.76, False),
    ([("пальтоңыз", 6.78)], 7.48, False),
    ([("арнайы", 7.50), ("аппаратпен", 7.82)], 8.38, False),
    ([("түтіктерінен", 8.40)], 9.12, False),
    ([("тазартылып,", 9.14)], 9.78, False),
    ([("*кәсіби", 9.80), ("*үтікпен", 10.38)], 10.72, True),
    ([("үтіктеледі.", 10.74)], 11.44, False),
    ([("Осылайша", 11.46)], 12.20, False),
    ([("киіміңіздің", 12.22)], 12.88, False),
    ([("бастапқы", 12.90), ("көрінісін", 13.40)], 13.90, True),
    ([("қалпына", 13.92), ("келтіруге", 14.30)], 14.92, False),
    ([("көмектесеміз.", 14.94)], 15.58, False),
    ([("Сонымен", 15.60), ("қатар", 16.32)], 16.70, True),
    ([("күртеше,", 16.72), ("костюм", 17.64)], 18.24, False),
    ([("және", 18.26), ("ерекше", 18.52)], 19.02, True),
    ([("күтімді", 19.04), ("қажет", 19.48), ("ететін", 19.90)], 20.26, False),
    ([("киімдерді", 20.28), ("де", 20.88)], 21.02, False),
    ([("*кәсіби", 21.04), ("түрде", 21.54)], 21.74, True),
    ([("тазалаймыз.", 21.76)], 22.52, False),
    ([("Әр", 22.54), ("киімге", 23.12)], 23.60, False),
    ([("*жеке", 23.62), ("*күтім,", 23.94)], 24.38, True),
    ([("сапалы", 24.40), ("әрі", 24.88)], 25.16, True),
    ([("қауіпсіз", 25.18), ("тазалау.", 25.68)], 26.16, False),
    ([("Келіңіздер,", 26.18)], 26.88, False),
    ([("біз", 26.90), ("сіздерді", 27.16)], 27.52, True),
    ([("Шымкент", 27.54), ("қаласы,", 28.00)], 28.32, False),
    ([("Шаяхметов", 28.34), ("3/2", 29.08)], 29.82, True),
    ([("мекенжайында", 29.84)], 30.36, False),
    ([("күтетін", 30.38), ("боламыз.", 30.80)], DUR, False),
]


def pos_y(t):
    if t >= BROLL[1]:
        return 520      # outside: above her head
    return 1150         # coat / process shots: a little under the centre


for item in L:
    if item:
        words, end, drop = item
        line(words, end, pos_y(words[0][1]), drop=drop)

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
Style: Cap,KMB,84,&H00FFFFFF&,&H00FFFFFF&,&H00000000&,&H70000000&,0,0,0,0,100,100,0,0,1,0,3,5,0,0,0,1
Style: Rev,KMB,78,&H00FFFFFF&,{GREY},&H00000000&,&H70000000&,0,0,0,0,100,100,0,0,1,0,3,5,0,0,0,1
Style: Big,KOsw,190,{BLUE},{BLUE},&H00FFFFFF&,&H64000000&,0,0,0,0,100,100,0,0,1,0,3,5,0,0,0,1\nStyle: Script,KAnd,140,&H00FFFFFF&,&H00FFFFFF&,&H00000000&,&H64000000&,0,0,0,0,100,100,0,0,1,0,3,5,0,0,0,1
Style: Addr,KMB,50,&H00472A0E&,&H00472A0E&,&H00FFFFFF&,&H00000000&,0,0,0,0,100,100,0,0,3,18,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"
ass_path = os.path.join(WORK, "captions.ass")
open(ass_path, "w").write(ass)

blur = "+".join(f"between(t,{c:.3f},{c + 0.06:.3f})" for c in CUTS)
vf = f"gblur=sigma=12:enable='{blur}',ass={ass_path}:fontsdir={FONTS}"

if SKETCH:
    from PIL import Image
    times = [0.9, 1.9, 2.4, 3.2, 4.1, 5.9, 10.5, 28.9]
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


# six sounds, on the key words only
place(hit(), 1.14, 0.55)      # ДӘЛ ОСЫЛАЙ
place(swish(), 2.10, 0.35)    # түтіліп (handwritten)
place(pop_s(), 4.28, 0.30)    # Kiimchistka
place(pop_s(1100), 9.80, 0.28)   # кәсіби үтікпен
place(pop_s(1000), 23.62, 0.28)  # жеке күтім
place(ding(), 27.54, 0.25)    # address card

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
