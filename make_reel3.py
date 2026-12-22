"""Simple version of the coat-journey Reel: the user's own caption text laid nicely over the clips,
no logo end card. Text is drawn as PNG overlays (so emoji render in colour) and faded in/out.

usage: make_reel3.py clips_dir music_source.mp4 workdir out.mp4
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

CLIPS, MUSIC_SRC, WORK, OUT = sys.argv[1:5]
os.makedirs(WORK, exist_ok=True)
W, H, FPS = 1080, 1920, 30
MUSIC = 21.55


def run(cmd):
    subprocess.run(cmd, check=True)


def find(suffix):
    return next(os.path.join(CLIPS, f) for f in os.listdir(CLIPS) if f.endswith(suffix))


SF = find("SF-Pro-Display-Semibold.otf")
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

# (clip, source start, output duration, speed, text index)
SHOTS = [
    ("1439", 0.6, 1.8, 1.5, 0), ("1440", 1.0, 2.0, 1.5, 0),
    ("1441", 0.5, 2.0, 1.5, 1), ("1442", 1.0, 2.0, 1.5, 1),
    ("1443", 0.5, 2.0, 1.5, 2), ("1444", 0.8, 1.8, 1.5, 2),
    ("1452", 0.5, 2.0, 1.5, 3), ("1453", 1.0, 2.0, 1.8, 3), ("1456", 1.0, 1.8, 1.5, 3),
    ("1460", 1.0, 2.0, 1.5, 4), ("1461", 0.5, 1.8, 1.5, 4), ("1462", 2.0, 2.0, 2.0, 4), ("1463", 0.5, 2.0, 1.5, 4),
    ("1464", 1.0, 2.0, 1.5, 5), ("1465", 1.0, 2.0, 2.5, 5),
    ("1466", 1.0, 8.8, 1.0, 6),  # play to the end: the client shows the packed coat
]
# the user's text, split over the story
TEXTS = [
    dict(lines=["Пальтоңыз түтеленіп", "кетті ме? 🧥"], size=58),
    dict(lines=["Лақтыруға асықпаңыз!"]),
    dict(lines=["Біз оны тазалап,"]),
    dict(lines=["бумен үтіктеп,"]),
    dict(lines=["түтілген жерлерін кетіріп,"]),
    dict(lines=["жаңа күйіне келтіреміз ✨"]),
    dict(lines=["📍 Шымкент, Шаяхметов көшесі, 3/2", "📞 +7 702 000 5000"], size=40, light=True),
]
SIZE = 50
BLUE, NAVY = (59, 151, 241), (14, 42, 71)
LEFT, BOTTOM = 96, 1500   # left-aligned stack, inside the Reels safe zone (x 78-888 below y 1195)

# ---------------------------------------------------------------- video shots
segs, spans, t = [], {}, 0.0
for i, (n, s, dur, sp, ti) in enumerate(SHOTS):
    nfr = round(dur * FPS)
    out = os.path.join(WORK, f"s_{n}_{s}_{dur}_{sp}.mp4")
    if not os.path.exists(out):
        z = f"1+0.05*(0.5-0.5*cos(PI*on/{nfr - 1}))"
        vf = (f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,"
              f"crop={W}:{H},scale=1620:2880,"
              f"zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps={FPS},"
              f"eq=contrast=1.05:saturation=1.07,format=yuv420p,trim=end_frame={nfr},setpts=N/{FPS}/TB")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s}", "-t", f"{dur * sp + 0.2}", "-i", find(f"IMG_{n}.mov"),
             "-an", "-vf", vf, "-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "15", out])
    real = nfr / FPS
    a, _ = spans.get(ti, (t, t))
    spans[ti] = (a, t + real)
    t += real
    segs.append(out)
TOTAL = t

with open(os.path.join(WORK, "list.txt"), "w") as f:
    f.writelines(f"file '{os.path.abspath(p)}'\n" for p in segs)
raw = os.path.join(WORK, "raw.mp4")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(WORK, "list.txt"),
     "-c", "copy", raw])


# ---------------------------------------------------------------- text overlays
def is_emoji(ch):
    return ord(ch) > 0x2600


def draw_line(img, text, size, cy):
    """centre a line of text with colour emoji, white with soft shadow"""
    f = ImageFont.truetype(SF, size)
    ef = ImageFont.truetype(EMOJI, 109)
    esz = int(size * 1.05)
    parts, width = [], 0
    for ch in text:
        if is_emoji(ch):
            parts.append(("e", ch, esz))
            width += esz
        else:
            if parts and parts[-1][0] == "t":
                parts[-1] = ("t", parts[-1][1] + ch, 0)
            else:
                parts.append(("t", ch, 0))
    width = sum(esz if p[0] == "e" else f.getlength(p[1]) for p in parts)
    x = (W - width) / 2
    asc, desc = f.getmetrics()
    top = cy - (asc + desc) / 2
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    d = ImageDraw.Draw(img)
    for kind, val, _ in parts:
        if kind == "t":
            sd.text((x + 2, top + 4), val, font=f, fill=(0, 0, 0, 150))
            d.text((x, top), val, font=f, fill="white")
            x += f.getlength(val)
        else:
            em = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
            ImageDraw.Draw(em).text((0, 0), val, font=ef, embedded_color=True)
            em = em.crop(em.getbbox()).resize((esz, esz), Image.LANCZOS)
            img.alpha_composite(em, (int(x), int(cy - esz / 2 - size * 0.06)))
            x += esz
    shadow = shadow.filter(ImageFilter.GaussianBlur(8))
    base = Image.new("RGBA", img.size, (0, 0, 0, 0))
    base.alpha_composite(shadow)
    base.alpha_composite(img)
    return base


def pill_line(img, text, size, x, y, bg, fg):
    """one rounded pill with text (and colour emoji), top-left at x,y; returns pill height"""
    f = ImageFont.truetype(SF, size)
    ef = ImageFont.truetype(EMOJI, 109)
    esz = int(size * 1.0)
    parts = []
    for ch in text:
        if is_emoji(ch):
            parts.append(("e", ch))
        elif parts and parts[-1][0] == "t":
            parts[-1] = ("t", parts[-1][1] + ch)
        else:
            parts.append(("t", ch))
    tw = sum(esz if k == "e" else f.getlength(v) for k, v in parts)
    padx, pady = int(size * 0.55), int(size * 0.32)
    asc, desc = f.getmetrics()
    th = int(size * 1.02)
    h = th + 2 * pady
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x, y + 6, x + tw + 2 * padx, y + h + 6), radius=h // 2 - 4, fill=(0, 0, 0, 90))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x, y, x + tw + 2 * padx, y + h), radius=h // 2 - 4, fill=bg)
    cx, cy = x + padx, y + h / 2
    for k, v in parts:
        if k == "t":
            d.text((cx, cy), v, font=f, fill=fg, anchor="lm")
            cx += f.getlength(v)
        else:
            em = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
            ImageDraw.Draw(em).text((0, 0), v, font=ef, embedded_color=True)
            em = em.crop(em.getbbox()).resize((esz, esz), Image.LANCZOS)
            img.alpha_composite(em, (int(cx), int(cy - esz / 2)))
            cx += esz
    return h, tw + 2 * padx


overlays = []
for ti, spec in enumerate(TEXTS):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    size = spec.get("size", SIZE)
    bg = (255, 255, 255, 240) if spec.get("light") else BLUE + (255,)
    fg = NAVY if spec.get("light") else (255, 255, 255)
    hs = [pill_line(Image.new("RGBA", (W, H)), l, size, 0, 0, bg, fg)[0] for l in spec["lines"]]
    gap = 12
    y = BOTTOM - sum(hs) - gap * (len(hs) - 1)
    for l, h in zip(spec["lines"], hs):
        _, w = pill_line(img, l, size, LEFT, y, bg, fg)
        assert LEFT + w <= 888, (l, w)
        y += h + gap
    p = os.path.join(WORK, f"text{ti}.png")
    img.save(p)
    overlays.append((p, *spans[ti]))

# ---------------------------------------------------------------- compose
cmd = ["ffmpeg", "-v", "error", "-y", "-i", raw]
for p, a, b in overlays:
    cmd += ["-loop", "1", "-t", f"{TOTAL}", "-i", p]
cmd += ["-ss", f"{MUSIC}", "-i", MUSIC_SRC, "-ss", "26", "-t", "12", "-i", MUSIC_SRC]
fc, last = [], "0:v"
for k, (p, a, b) in enumerate(overlays):
    a0 = a + 0.1
    b0 = b - 0.05 if b < TOTAL - 0.1 else TOTAL
    fc.append(f"[{k + 1}:v]format=rgba,fade=t=in:st={a0:.2f}:d=0.3:alpha=1,"
              f"fade=t=out:st={b0 - 0.25:.2f}:d=0.25:alpha=1[o{k}]")
    fc.append(f"[{last}][o{k}]overlay=x=0:y='24*max(0,1-(t-{a0:.2f})/0.3)':enable='between(t,{a0:.2f},{b0:.2f})'[v{k}]")
    last = f"v{k}"
m = len(overlays) + 1
fc.append(f"[{m}:a]atrim=end=35.3[ma];[{m + 1}:a]asetpts=PTS-STARTPTS[mb];[ma][mb]acrossfade=d=2[mus]")
fc.append(f"[mus]afade=t=in:d=0.3,afade=t=out:st={TOTAL - 1.5:.2f}:d=1.5,"
          f"loudnorm=I=-14:TP=-1.5:LRA=11[a]")
cmd += ["-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "[a]", "-r", str(FPS),
        "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{TOTAL}", "-movflags", "+faststart", OUT]
run(cmd)
print(f"done {OUT} {TOTAL:.2f}s")
