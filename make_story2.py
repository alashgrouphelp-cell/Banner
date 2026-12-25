"""Instagram story from the reception clip (story 2), same look as story 1. Picture untouched (720x1280 native, no zoom).
The clip's old burned-in question is covered by a clean white rounded card with the same words;
then a centred hook (condensed caps + handwritten line) and an address/phone card at the end.
The clip has no sound: three soft sounds on the text.

usage: make_story1.py source.mov fontsdir workdir out.mp4 [--sketch out.jpg]
"""
import math, os, subprocess, sys, wave
import numpy as np

SRC, FONTS, WORK, OUT = sys.argv[1:5]
SKETCH = sys.argv[sys.argv.index("--sketch") + 1] if "--sketch" in sys.argv else None
os.makedirs(WORK, exist_ok=True)
W, H, SR = 1080, 1920, 48000
BLUE, NAVY, WHITE = "&H00F1973B&", "&H00472A0E&", "&H00FFFFFF&"
DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC],
                           capture_output=True, text=True).stdout)


def ts(x):
    h, r = divmod(max(0.0, x), 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def rrect(w, h, r):
    k = 0.55 * r
    return (f"m {r} 0 l {w - r} 0 b {w - r + k} 0 {w} {r - k} {w} {r} l {w} {h - r} "
            f"b {w} {h - r + k} {w - r + k} {h} {w - r} {h} l {r} {h} b {r - k} {h} 0 {h - r + k} 0 {h - r} "
            f"l 0 {r} b 0 {r - k} {r - k} 0 {r} 0")


ev = []
# 1) card over the old question (old text sits at about y 190-345)
CW, CH = 980, 330
cx, cy = 540, 335
pop = "\\fscx85\\fscy85\\t(0,180,\\fscx102\\fscy102)\\t(180,260,\\fscx100\\fscy100)"
ev.append(f"Dialogue: 1,{ts(0)},{ts(DUR)},Box,,0,0,0,,{{\\an7\\pos({cx - CW // 2},{cy - CH // 2})\\c{WHITE}\\bord0\\shad0\\p1}}{rrect(CW, CH, 44)}")
ev.append(f"Dialogue: 2,{ts(0.15)},{ts(DUR)},Card,,0,0,0,,{{\\an5\\pos({cx},{cy})\\fad(200,0){pop}}}"
          f"Дақ кетпей жатыр ма? Бізге көрсетіңіз!\\N{{\\c{BLUE}}}Киіміңіздің жағдайын бағалап,\\Nтазалау жолын ұсынамыз.")

# only the top card is kept (user asked to drop the rest)
HA = CA = None

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Box,Arial,20,{WHITE},{WHITE},&H00000000&,&H00000000&,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Card,KMB,58,{NAVY},{NAVY},&H00000000&,&H00000000&,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: Big,KOsw,190,{BLUE},{BLUE},&H00FFFFFF&,&H64000000&,0,0,0,0,100,100,0,0,1,0,3,5,0,0,0,1
Style: Script,KAnd,140,{WHITE},{WHITE},&H00000000&,&H64000000&,0,0,0,0,100,100,0,0,1,0,3,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"
ass_path = os.path.join(WORK, "story.ass")
open(ass_path, "w").write(ass)
vf = f"ass={ass_path}:fontsdir={FONTS}"

if SKETCH:
    from PIL import Image
    ims = []
    for i, t in enumerate([1.0, 20.0, 38.0]):
        p = os.path.join(WORK, f"sk{i}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-ss", f"{t}", "-frames:v", "1", "-vf", vf, p], check=True)
        ims.append(Image.open(p).resize((480, 853)))
    c = Image.new("RGB", (480 * 3 + 20, 853), "white")
    for i, im in enumerate(ims):
        c.paste(im, (i * 490, 0))
    c.save(SKETCH, quality=90); print("sketch", SKETCH); sys.exit()

# sounds
rng = np.random.default_rng(3); n = int(DUR * SR); sfx = np.zeros(n, np.float32)


def place(x, at, g):
    i = int(at * SR); j = min(n, i + len(x)); sfx[i:j] += (x[: j - i] * g).astype(np.float32)


def pop_s(f0=900, dur=0.12):
    t = np.arange(int(dur * SR)) / SR
    x = np.sin(2 * np.pi * (f0 + 600 * np.exp(-t * 40)) * t) * np.exp(-t * 35); return x / np.abs(x).max()


def hit(dur=0.7):
    t = np.arange(int(dur * SR)) / SR; f = 55 + 80 * np.exp(-t * 20)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) + rng.standard_normal(len(t)) * np.exp(-t * 70) * 0.3
    return x / np.abs(x).max()


def ding(dur=0.9):
    t = np.arange(int(dur * SR)) / SR
    x = (np.sin(2 * np.pi * 1318.5 * t) + 0.5 * np.sin(2 * np.pi * 1975.5 * t)) * np.exp(-t * 5); return x / np.abs(x).max()


place(pop_s(), 0.15, 0.35)
sp = os.path.join(WORK, "sfx.wav")
with wave.open(sp, "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(sfx, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-i", sp, "-map", "0:v", "-map", "1:a", "-vf", vf,
                "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-shortest", "-movflags", "+faststart", OUT], check=True)
print("done", OUT)
