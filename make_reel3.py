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
    ("1466", 1.0, 4.5, 1.3, 6),
]
# the user's text, split over the story
TEXTS = [
    dict(lines=["Пальтоңыз түтеленіп", "кетті ме? 🧥"], size=86),
    dict(lines=["Лақтыруға асықпаңыз!"], size=72),
    dict(lines=["Біз оны тазалап,"], size=72),
    dict(lines=["бумен үтіктеп,"], size=72),
    dict(lines=["түтілген жерлерін кетіріп,"], size=72),
    dict(lines=["жаңа күйіне келтіреміз ✨"], size=72),
    dict(lines=["📍 Шымкент, Шаяхметов көшесі, 3/2", "📞 +7 702 000 5000"], size=48, panel=True),
]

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


overlays = []
for ti, spec in enumerate(TEXTS):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    n = len(spec["lines"])
    gap = spec["size"] * 1.25
    cy0 = 1100 - gap * (n - 1) / 2 if not spec.get("panel") else 1300 - gap * (n - 1) / 2
    if spec.get("panel"):
        # frosted dark panel behind the contact details
        f = ImageFont.truetype(SF, spec["size"])
        wmax = max(f.getlength(l) for l in spec["lines"]) + 80
        ph = gap * n + 50
        panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(panel).rounded_rectangle(
            ((W - wmax) / 2, cy0 - gap / 2 - 25, (W + wmax) / 2, cy0 - gap / 2 - 25 + ph),
            radius=34, fill=(10, 20, 35, 150))
        img.alpha_composite(panel)
    for k, line in enumerate(spec["lines"]):
        img = draw_line(img, line, spec["size"], cy0 + k * gap)
    p = os.path.join(WORK, f"text{ti}.png")
    img.save(p)
    overlays.append((p, *spans[ti]))

# ---------------------------------------------------------------- compose
cmd = ["ffmpeg", "-v", "error", "-y", "-i", raw]
for p, a, b in overlays:
    cmd += ["-loop", "1", "-t", f"{TOTAL}", "-i", p]
cmd += ["-ss", f"{MUSIC}", "-t", f"{TOTAL}", "-i", MUSIC_SRC]
fc, last = [], "0:v"
for k, (p, a, b) in enumerate(overlays):
    a0 = a + 0.1
    b0 = b - 0.05 if b < TOTAL - 0.1 else TOTAL
    fc.append(f"[{k + 1}:v]format=rgba,fade=t=in:st={a0:.2f}:d=0.3:alpha=1,"
              f"fade=t=out:st={b0 - 0.25:.2f}:d=0.25:alpha=1[o{k}]")
    fc.append(f"[{last}][o{k}]overlay=0:0:enable='between(t,{a0:.2f},{b0:.2f})'[v{k}]")
    last = f"v{k}"
m = len(overlays) + 1
fc.append(f"[{m}:a]afade=t=in:d=0.3,afade=t=out:st={TOTAL - 1.5:.2f}:d=1.5,"
          f"loudnorm=I=-14:TP=-1.5:LRA=11[a]")
cmd += ["-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "[a]", "-r", str(FPS),
        "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{TOTAL}", "-movflags", "+faststart", OUT]
run(cmd)
print(f"done {OUT} {TOTAL:.2f}s")
