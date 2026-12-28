"""Brown-jacket cleaning video (IMG_3256-3261, same cuts as reel 7), with the text of the old story
(KIIMCHISTKA - professional dry cleaning in Shymkent + four check points) on story-style white cards
that slide down from the top one at a time. Original sound, a soft pop per card.

usage: make_reel9.py uploads_dir fontsdir workdir out.mp4 [--sketch out.jpg]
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

CLIPS = [  # file, start, length
    ("c81af0e3-IMG_3256.mov", 0.8, 2.8),
    ("0f4e936c-IMG_3257.mov", 0.4, 2.6),
    ("2e376f21-IMG_3258.mov", 1.0, 2.7),
    ("2d0b347f-IMG_3259.mov", 1.5, 2.7),
    ("88113220-IMG_3260.mov", 1.5, 2.7),
    ("14781b90-IMG_3261.mp4", 2.5, 3.2),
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


CW, CYC, DROP = 980, 300, 180
CARDS = [  # lines, start, check icon
    (["KIIMCHISTKA —", "Шымкенттегі кәсіби", "химиялық тазалау"], 0.25, False),
    (["Қиын дақтарды кәсіби тазалау"], 3.6, True),
    (["Киіміңізге ұқыпты күтім"], 6.9, True),
    (["Жылдам әрі сапалы қызмет"], 10.2, True),
    (["Әр киімге жеке көзқарас"], 13.5, True),
]
SIZE = min(84, int(64 * 840 / max(tw(l, "KMB", 64) + (90 if chk else 0) for ls, _, chk in CARDS for l in ls)))
ICON = 76
TICK = "m 18 39 l 32 53 l 59 24 l 53 18 l 32 41 l 24 33"
ev = []
for k, (ls, a, chk) in enumerate(CARDS):
    b = CARDS[k + 1][1] if k + 1 < len(CARDS) else DUR
    fade = f"\\fad(200,{0 if k + 1 == len(CARDS) else 150})"
    ch = 120 + int(SIZE * 1.15 * len(ls))
    x0, y0 = 540 - CW // 2, 250   # every card hangs from the same top edge, under the story header
    CYC = y0 + ch // 2

    def mv(x, y):
        return f"\\move({round(x)},{round(y - DROP)},{round(x)},{round(y)},0,260)"
    ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Box,,0,0,0,,{{\\an7{mv(x0, y0 + 8)}\\c&H000000&\\alpha&HB4&\\blur10{fade}\\p1}}{rrect(CW, ch, 44)}")
    ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Box,,0,0,0,,{{\\an7{mv(x0, y0)}\\c{WHITE}{fade}\\p1}}{rrect(CW, ch, 44)}")
    if chk:
        t = ls[0]
        gw = ICON + 24 + tw(t, "KMB", SIZE)
        gx = 540 - gw / 2
        ev.append(f"Dialogue: 2,{ts(a)},{ts(b)},Box,,0,0,0,,{{\\an7{mv(gx, CYC - ICON / 2)}\\c{BLUE}{fade}\\p1}}{rrect(ICON, ICON, ICON // 2)}")
        ev.append(f"Dialogue: 3,{ts(a)},{ts(b)},Box,,0,0,0,,{{\\an7{mv(gx, CYC - ICON / 2)}\\c{WHITE}{fade}\\p1}}{TICK}")
        ev.append(f"Dialogue: 2,{ts(a)},{ts(b)},Card,,0,0,0,,{{\\an4{mv(gx + ICON + 24, CYC)}{fade}}}{t}")
    else:
        for i, l in enumerate(ls):
            y = CYC + (i - (len(ls) - 1) / 2) * SIZE * 1.15
            col = "" if i == 0 else f"\\c{BLUE}"
            ev.append(f"Dialogue: 2,{ts(a)},{ts(b)},Card,,0,0,0,,{{\\an5{mv(540, y)}{col}{fade}}}{l}")

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Box,Arial,20,{WHITE},{WHITE},&H00000000&,&H00000000&,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Card,KMB,{SIZE},&H00472A0E&,&H00472A0E&,&H00000000&,&H00000000&,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"
ass_path = os.path.join(WORK, "cards.ass")
open(ass_path, "w").write(ass)
vf = f"ass={ass_path}:fontsdir={FONTS}"

if SKETCH:
    from PIL import Image
    ims = []
    for i, t in enumerate([2.0, 5.0, 8.5, 15.5]):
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
for _, a, _ in CARDS:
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
