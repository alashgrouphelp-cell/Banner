"""School reel: six key phrases in heavy type (yellow wide line + white condensed line) on a soft
glass strip, the remaining spoken words small underneath. Every line is fitted inside the safe margins.

usage: make_school_reel.py source.mp4 fontsdir out.mp4 [--plan school_reel2_plan.py] [--sketch out.jpg]
Without --plan it builds the first reel; a plan file replaces DUR, BLOCKS, HITS, SHIFTS, SOFT, TIGHT and REFRAME.
"""
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

SRC, FONTS, OUT = sys.argv[1:4]
SKETCH = sys.argv[sys.argv.index("--sketch") + 1] if "--sketch" in sys.argv else None
W, H, FPS, DUR = 1080, 1920, 30, 26.05
YELLOW, WHITE = (255, 214, 10), (255, 255, 255)

# Safe zone from the client's template (720x1280 scaled by 1.5): x 78-999, y 222-1194,
# and below that down to 1542 only x 78-888. Every line has to sit inside it and clear of people.
ZONE = [(78, 222, 999, 1194), (78, 222, 888, 1542)]
FULL, RIGHT = (90, 990), (490, 994)      # RIGHT keeps off the portraits painted on the left of the wall

# start, end, top, (left, right), [(kind, appears at, text)], [(from, to, small words)]
BLOCKS = [
    (0.00, 3.60, 388, FULL, [("y", 1.18, "АҒЫЛШЫН ТІЛІ ЖӘНЕ"), ("w", 2.08, "ТЕРЕҢДЕТІЛГЕН МАТЕМАТИКА")],
     [(0.00, 3.60, "бірінші сыныптан бастап")]),
    (3.66, 8.55, 388, (190, 890), [("w", 3.66, "LEADER МЕКТЕБІНДЕ")],
     [(4.90, 5.50, "білім беру"), (5.50, 7.16, "«Білім-Инновация» лицейлері"),
      (7.16, 8.55, "жүйесі бойынша жүргізіледі")]),
    (8.60, 14.14, 388, FULL, [("y", 9.42, "15-16 ОҚУШЫ"), ("w", 12.20, "НЕБӘРІ 10 ОҚУШЫ")],
     [(8.60, 10.90, "әр сыныпта"), (10.90, 13.50, "ал бастауыш сыныптарда"), (13.50, 14.14, "білім алады")]),
    (14.18, 15.35, 400, FULL, [], [(14.18, 15.35, "бұл әр балаға")]),
    (15.35, 17.24, 388, RIGHT, [("w", 15.35, "ЖЕКЕ КӨҢІЛ"), ("w", 15.75, "БӨЛУГЕ")],
     [(16.34, 17.24, "мүмкіндік береді")]),
    (17.26, 18.84, 388, FULL, [("y", 17.26, "ҮШ МЕЗГІЛ"), ("w", 18.20, "ТАМАҚТАНУ")], []),
    (18.84, 20.23, 500, FULL, [], [(18.84, 20.23, "қосымша үйірмелер және")]),
    (20.23, 21.69, 400, FULL, [], [(20.23, 20.76, "тасымалдау"), (20.76, 21.69, "қызметі бар")]),
    (21.72, 24.02, 354, (455, 994), [], [(21.72, 22.76, "балаңыздың сапалы"), (22.76, 23.38, "білім алғанын"),
                                         (23.38, 24.02, "қаласаңыз")]),
    (24.02, 26.05, 388, (560, 994), [("y", 24.02, "ДӘЛ ҚАЗІР БІЗГЕ"), ("w", 24.92, "ХАБАРЛАСЫҢЫЗ")], []),
]
# (from, to, pixels, mirror): slide the picture down so the plate and words fit above the heads;
# the new strip on top is a smooth smear of the edge, or its mirror image on patterned walls
SHIFTS = []
HITS = [2.08, 3.66, 12.20, 15.35, 24.92]   # five key phrases get a whoosh + hit
# reframed shots: (first frame, end frame, source prefix or None for SRC, its first frame, its end frame,
# (x, y, width) of the 9:16 crop in 1080x1920 coordinates)
# the two boys filled this shot up to the top edge, so reel 2's trophy shelves stand in
REFRAME = [(607, 651, "aaa130e7", 500, 544, (0, 0, 1080))]
TIGHT = (15.35,)                         # block starts whose small line sits closer to the heavy ones
BADGE = (319, 224, 440, 136)             # red plate, on screen from first to last frame: x, y, width, height
SOFT = ()                                # block starts whose small line also gets the blur strip
if "--plan" in sys.argv:
    exec(open(sys.argv[sys.argv.index("--plan") + 1]).read())
FACE = {"y": ("SchoolWide.ttf", None, 74), "w": ("SchoolTight.ttf", None, 210),
        "s": ("Montserrat%5Bwght%5D.ttf", 700, 52)}


def fitted(kind, text, maxw):
    name, weight, size = FACE[kind]
    while True:
        f = ImageFont.truetype(f"{FONTS}/{name}", size)
        if weight:
            f.set_variation_by_axes([weight])
        x0, y0, x1, y1 = f.getbbox(text)
        if x1 - x0 <= maxw:
            return f, (x0, y0, x1, y1)
        size -= 1


def badge():
    """The red enrolment plate from the client's screenshot: two centred white lines and a pushpin."""
    k = 3
    f = ImageFont.truetype(f"{FONTS}/Inter.ttf", 37 * k)
    f.set_variation_by_axes([32, 750])
    im = Image.new("RGBA", (BADGE[2] * k, BADGE[3] * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 24 * k, fill=(182, 27, 29, 255))
    pin = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(pin).text((0, 0), "\U0001F4CC", font=ImageFont.truetype(
        "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109), embedded_color=True)
    pin = pin.crop(pin.getbbox()).resize((40 * k, 40 * k), Image.LANCZOS)
    one, two = "1-10 СЫНЫПТАРҒА", "ҚАБЫЛДАУ"
    w = d.textlength(one, font=f)
    x, y1, y2 = (im.width - w - 46 * k) / 2, 47 * k, 93 * k
    im.alpha_composite(pin, (round(x), y1 - 20 * k))
    d.text((x + 46 * k, y1), one, font=f, fill="white", anchor="lm")
    d.text((im.width / 2, y2), two, font=f, fill="white", anchor="mm")
    return im.resize((BADGE[2], BADGE[3]), Image.LANCZOS)


CACHE = {}


def sprite(kind, text, maxw=900):
    """Text with a soft shadow; returns image, pad, ink width, ink height."""
    if (kind, text, maxw) not in CACHE:
        f, (x0, y0, x1, y1) = fitted(kind, text, maxw)
        pad, w, h = 40, x1 - x0, y1 - y0
        ink = Image.new("L", (w + 2 * pad, h + 2 * pad), 0)
        ImageDraw.Draw(ink).text((pad - x0, pad - y0), text, font=f, fill=255)
        sh = ink.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, int(v * (1.5 if kind == "s" else 0.9))))
        if kind == "s":            # a tight dark rim keeps small words readable on bright windows
            rim = ink.filter(ImageFilter.GaussianBlur(3)).point(lambda v: min(215, int(v * 1.7)))
            sh = ImageChops.lighter(sh, rim)
        im = Image.new("RGBA", ink.size, (0, 0, 0, 0))
        im.putalpha(sh)
        top = Image.new("RGBA", ink.size, (YELLOW if kind == "y" else WHITE) + (0,))
        top.putalpha(ink)
        CACHE[kind, text, maxw] = (Image.alpha_composite(im, top), pad, w, h)
    return CACHE[kind, text, maxw]


PLATE = badge()


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def put(frame, spr, y, k, cx):
    """Draw centred at y; k 0..1 brings it in from blurred and slightly small to sharp."""
    im, pad, w, h = spr
    if k < 1:
        im = im.filter(ImageFilter.GaussianBlur((1 - k) * 14))
        s = 0.86 + 0.14 * k
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        im.putalpha(im.getchannel("A").point(lambda v: int(v * k)))
    x, yy = round(cx - im.width / 2), round(y + h / 2 - im.height / 2)
    assert y >= BADGE[1] + BADGE[3] + 14, "runs into the red plate"
    l, t, r, b = cx - w / 2, y, cx + w / 2, y + h
    assert any(l >= z[0] and t >= z[1] and r <= z[2] and b <= z[3] for z in ZONE), "outside the safe zone"
    frame.paste(im, (x, yy), im)


def compose(frame, t):
    for a, b, down, mirror in SHIFTS:
        if not a <= t < b:
            continue
        px = np.asarray(frame)
        # new wall above: the top rows averaged and smoothed sideways, so no streaks show
        row = Image.fromarray(np.repeat(px[:6].mean(0, keepdims=True).astype(np.uint8), down, 0))
        row = px[down:0:-1] if mirror else np.asarray(row.filter(ImageFilter.GaussianBlur(12)))
        frame = Image.fromarray(np.concatenate([row, px[:-down]]))
    for a, b, top, (left, right), heads, small in BLOCKS:
        if not a <= t < b:
            continue
        cx, maxw = (left + right) / 2, right - left
        rows, y = [], top
        for kind, at, text in heads:
            spr = sprite(kind, text, maxw)
            rows.append((spr, y, at))
            y += spr[3] + 22
        glass = max((ease((t - at) / 0.25) for _, _, at in rows), default=0)
        bottom = y - 22 + 34
        # the strip only covers the lines already on screen and grows with the next one
        low = top
        for spr, yy, at in rows:
            low += (yy + spr[3] + 34 - low) * ease((t - at) / 0.25)
        if a in SOFT:
            glass, low = ease((t - a) / 0.25), max(low, bottom + 22 + 66)
        low = round(low)
        if glass > 0:              # feathered blur strip behind the heavy lines
            box = (0, top - 110, W, low + 76)
            part = frame.crop(box)
            blur = part.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.92))
            m = np.zeros((box[3] - box[1], W), np.uint8)
            m[74:-74, 0 if left < 100 else left - 10:W if right > 980 else right + 10] = int(150 * glass)        # barely visible on purpose
            part.paste(blur, (0, 0), Image.fromarray(m).filter(ImageFilter.GaussianBlur(32)))
            frame.paste(part, box[:2])
        for spr, yy, at in rows:
            if t >= at:
                put(frame, spr, yy, ease((t - at + 1 / FPS) / 0.25), cx)
        for p, q, text in small:
            if p <= t < q:
                put(frame, sprite("s", text, max(maxw, 560) if a in TIGHT else maxw), bottom + (0 if a in TIGHT else 22), ease((t - p + 1 / FPS) / 0.12), cx)
    frame.paste(PLATE, BADGE[:2], PLATE)
    return frame


def reader(ss=0.0):
    return subprocess.Popen(
        ["ffmpeg", "-v", "error", "-ss", str(ss), "-i", SRC, "-vf",
         f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.4,fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        stdout=subprocess.PIPE)


def read(p):
    raw = p.stdout.read(W * H * 3)
    return Image.frombytes("RGB", (W, H), raw) if len(raw) == W * H * 3 else None



def reframed():
    out = {}
    for n0, n1, prefix, a, b, (x, y, w) in REFRAME:
        folder = os.path.dirname(os.path.abspath(SRC))
        path = SRC if prefix is None else next(os.path.join(folder, f) for f in os.listdir(folder) if f.startswith(prefix))
        raw = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", path, "-vf",
             f"fps={FPS},trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6",
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, check=True).stdout
        size = W * H * 3
        clip = [Image.frombytes("RGB", (W, H), raw[i * size:(i + 1) * size]) for i in range(len(raw) // size)]
        assert len(clip) == b - a, "reframed clip is short"
        for n in range(n0, n1):
            im = clip[(n - n0) * len(clip) // (n1 - n0)]
            out[n] = im.resize((W, H), Image.LANCZOS, box=(x, y, x + w, y + w * H / W))
    return out


SHOTS = reframed()


def picture(frame, t):
    return SHOTS.get(round(t * FPS), frame)


if SKETCH:
    times = [float(x) for x in sys.argv[sys.argv.index("--at") + 1].split(",")] if "--at" in sys.argv else [3.2, 6.3, 13.2, 16.0, 20.6, 25.4]
    rows = -(-len(times) // 5)
    sheet = Image.new("RGB", (5 * 410 + 10, rows * 721 + 10), "white")
    for i, t in enumerate(times):
        p = reader(t)
        fr = compose(picture(read(p), t), t)
        p.kill()
        if "--zone" in sys.argv:
            d = ImageDraw.Draw(fr)
            for g in range(200, H, 200):
                d.line((0, g, W, g), fill=(0, 255, 0), width=3)
                d.line((g, 0, g, H), fill=(0, 255, 0), width=3)
            for z in ZONE:
                d.rectangle(z, outline=(255, 0, 80), width=4)
        sheet.paste(fr.resize((400, 711), Image.LANCZOS), (10 + i % 5 * 410, 10 + i // 5 * 721))
    sheet.save(SKETCH, quality=92)
    sys.exit()



def effects(path, sr=48000):
    """Air whoosh rising into a short low hit with a bright click, landing on each key phrase."""
    rng, out = np.random.default_rng(7), np.zeros(int(DUR * sr))
    n = int(0.28 * sr)
    x = np.arange(n) / n
    noise = rng.standard_normal(n)
    soft = np.convolve(noise, np.ones(24) / 24, "same")
    whoosh = (soft * (1 - x) + (noise - soft) * x * 0.35) * x ** 2.5
    t = np.arange(int(0.4 * sr)) / sr
    hit = np.sin(2 * np.pi * (62 * t + 5.0 * (1 - np.exp(-t * 28)))) * np.exp(-t * 13)
    hit += 0.45 * np.sin(2 * np.pi * 1250 * t) * np.exp(-t * 75)
    hit *= np.minimum(t / 0.002, 1)
    whoosh, hit = whoosh / abs(whoosh).max() * 0.30, hit / abs(hit).max() * 0.50
    for at in HITS:
        i = int(at * sr)
        out[i - n:i] += whoosh
        out[i:i + len(hit)] += hit
    with wave.open(path, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(sr)
        w.writeframes((out * 32767).astype(np.int16).tobytes())


SFX = OUT + ".sfx.wav"
effects(SFX)
src = reader()
enc = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
     "-i", "-", "-i", SRC, "-i", SFX, "-filter_complex",
     "[1:a]aresample=48000,volume=-1.5dB[v];[2:a]aformat=channel_layouts=stereo[s];"
     "[v][s]amix=inputs=2:normalize=0,alimiter=limit=0.89:level=0[a]", "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
     "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(DUR), "-movflags", "+faststart", OUT],
    stdin=subprocess.PIPE)
n = 0
while (fr := read(src)) is not None:
    enc.stdin.write(compose(picture(fr, n / FPS), n / FPS).tobytes())
    n += 1
enc.stdin.close()
code = enc.wait()
os.remove(SFX)
sys.exit(code)
