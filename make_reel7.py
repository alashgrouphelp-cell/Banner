"""Jacket-cleaning reel: six process clips (IMG_3256-3261) cut to ~4 s each, with the four sentences
from the first video shown one by one in the account's card style (white rounded card, dark text,
blue label on the first card). Original sound of the clips, a soft pop when each card appears.

usage: make_reel7.py uploads_dir fontsdir workdir out.mp4 [--sketch out.jpg]
"""
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import ImageFont

UP, FONTS, WORK, OUT = sys.argv[1:5]
SKETCH = sys.argv[sys.argv.index("--sketch") + 1] if "--sketch" in sys.argv else None
WORK = os.path.abspath(WORK)
os.makedirs(WORK, exist_ok=True)
W, H, SR, FPS = 1080, 1920, 48000, 30
BLUE, NAVY, WHITE = "&H00F1973B&", "&H001E1614&", "&H00FFFFFF&"

CLIPS = [  # file, start, length (tight cuts, ~2.7 s each)
    ("e1b6cff7-IMG_3256.mov", 0.8, 2.8),
    ("e804f784-IMG_3257.mov", 0.4, 2.6),
    ("9308bc58-IMG_3258.mov", 1.0, 2.7),
    ("8361a86a-IMG_3259.mov", 1.5, 2.7),
    ("b62cf230-IMG_3260.mov", 1.5, 2.7),
    ("f42f98ea-IMG_3261.mp4", 2.5, 3.2),
]
DUR = sum(c[2] for c in CLIPS)


def run(cmd):
    subprocess.run(cmd, check=True)


# ---------------------------------------------------------------- picture + sound, concatenated
segs = []
for i, (f, a, n) in enumerate(CLIPS):
    out = os.path.join(WORK, f"s{i}.mov")
    segs.append(out)
    if os.path.exists(out):
        continue
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-i", os.path.join(UP, f), "-t", str(n),
         "-vf", f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,format=yuv420p",
         "-af", f"aresample={SR},aformat=channel_layouts=stereo", "-c:v", "libx264", "-preset", "slow", "-crf", "12",
         "-c:a", "pcm_s16le", out])
lst = os.path.join(WORK, "list.txt")
open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
base = os.path.join(WORK, "base.mov")
if not os.path.exists(base):
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])

# ---------------------------------------------------------------- cards
K = 0.64  # libass size -> PIL px for Montserrat


def tw(text, font, size):
    return ImageFont.truetype(os.path.join(FONTS, font + ".ttf"), round(size * K)).getlength(text)


def rrect(w, h, r):
    k = 0.55 * r
    return (f"m {r} 0 l {w - r} 0 b {w - r + k} 0 {w} {r - k} {w} {r} l {w} {h - r} "
            f"b {w} {h - r + k} {w - r + k} {h} {w - r} {h} l {r} {h} b {r - k} {h} 0 {h - r + k} 0 {h - r} "
            f"l 0 {r} b 0 {r - k} {r - k} 0 {r} 0")


def ts(x):
    h, r = divmod(max(0.0, x), 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


SIZE, LH = 86, 108          # font size, line height (ASS px)
TOP = 250                  # card top edge (below the Instagram header)
cut = [0.0]
for c in CLIPS:
    cut.append(cut[-1] + c[2])
CARDS = [  # lines (first line bold), start, end, label
    (["Уақыт өте киімге шаң,", "дақ пен жағымсыз иіс сіңеді."], 0.25, cut[2] - 0.15, "КІІМЧИСТКА"),
    (["Қымбат киіміңізді үйде жуып,", "тәуекелге бармаңыз!"], cut[2], cut[3] + 1.0, None),
    (["Әр матаның", "өзіне тән күтімі бар."], cut[3] + 1.0, cut[4] + 1.4, None),
    (["Біз киімнің ерекшелігін ескеріп,", "сәйкес тазалау әдісін таңдаймыз."], cut[4] + 1.4, DUR, None),
]
# one font size for all cards: the widest line fits 800 px
SIZE = min(86, int(86 * 800 / max(tw(c[0][0], "KMB", 86), *(tw(t, "KM5", 86) for c in CARDS for t in c[0][1:]))))
LH = int(SIZE * 1.26)
ev = []
POP = "\\fscx88\\fscy88\\t(0,160,\\fscx102\\fscy102)\\t(160,240,\\fscx100\\fscy100)"
for k, (lines, a, b, label) in enumerate(CARDS):
    fonts = ["KMB"] + ["KM5"] * (len(lines) - 1) if k == 0 else ["KMB"] * 1 + ["KM5"] * (len(lines) - 1)
    wmax = max(tw(t, f, SIZE) for t, f in zip(lines, fonts))
    cw, ch = int(wmax + 2 * 70), int(LH * len(lines) + 2 * 56)
    x0, y0 = 540 - cw // 2, TOP  # cards hang from the top, the jacket stays free
    fade = "\\fad(160,120)"
    # soft shadow, card
    ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Box,,0,0,0,,{{\\an7\\pos({x0},{y0 + 10})\\c&H000000&\\alpha&HA0&\\blur12{fade}\\p1}}{rrect(cw, ch, 46)}")
    ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Box,,0,0,0,,{{\\an7\\pos({x0},{y0})\\c{WHITE}{fade}\\p1}}{rrect(cw, ch, 46)}")
    for i, (t, f) in enumerate(zip(lines, fonts)):
        y = y0 + 56 + LH * i + LH // 2
        ev.append(f"Dialogue: 2,{ts(a)},{ts(b)},Txt,,0,0,0,,{{\\an5\\pos(540,{y})\\fn{f}{fade}}}{t}")
    if label:
        lw = tw(label, "KMB", 54)
        pw, ph = int(lw + 84), 92
        ev.append(f"Dialogue: 3,{ts(a)},{ts(b)},Box,,0,0,0,,{{\\an7\\pos({540 - pw // 2},{y0 + ch - ph // 2})\\c{BLUE}{fade}\\p1}}{rrect(pw, ph, 46)}")
        ev.append(f"Dialogue: 4,{ts(a)},{ts(b)},Txt,,0,0,0,,{{\\an5\\pos(540,{y0 + ch})\\fnKMB\\fs54\\c{WHITE}{fade}}}{label}")

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Box,Arial,20,{WHITE},{WHITE},&H00000000&,&H00000000&,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Txt,KM5,{SIZE},{NAVY},{NAVY},&H00000000&,&H00000000&,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"
ass_path = os.path.join(WORK, "cards.ass")
open(ass_path, "w").write(ass)
vf = f"ass={ass_path}:fontsdir={FONTS}"

if SKETCH:
    from PIL import Image
    ims = []
    for i, t in enumerate([2.0, cut[2] + 1.0, cut[4], cut[5] + 2.5]):
        p = os.path.join(WORK, f"sk{i}.png")
        run(["ffmpeg", "-v", "error", "-y", "-i", base, "-ss", f"{t}", "-frames:v", "1", "-vf", vf, p])
        ims.append(Image.open(p).resize((360, 640)))
    c = Image.new("RGB", (360 * 4 + 30, 640), "white")
    for i, im in enumerate(ims):
        c.paste(im, (i * 370, 0))
    c.save(SKETCH, quality=90)
    print("sketch", SKETCH, "dur", DUR)
    sys.exit()

# ---------------------------------------------------------------- a soft pop per card
n = int(DUR * SR)
sfx = np.zeros(n, np.float32)
tt = np.arange(int(0.12 * SR)) / SR
pop = np.sin(2 * np.pi * (900 + 600 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 35)
for _, a, _, _ in CARDS:
    i = int(a * SR)
    sfx[i:i + len(pop)] += (pop * 0.3).astype(np.float32)[: n - i]
sp = os.path.join(WORK, "sfx.wav")
with wave.open(sp, "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(sfx, -1, 1) * 32767).astype(np.int16).tobytes())
run(["ffmpeg", "-v", "error", "-y", "-i", base, "-i", sp, "-filter_complex",
     f"[0:v]{vf}[v];[1:a]aformat=channel_layouts=stereo[s];[0:a][s]amix=inputs=2:duration=first:normalize=0[a]",
     "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
     "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT])
print("done", OUT)
