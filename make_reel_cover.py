"""Reels cover (PNG 1080x1920) from a video frame, in the account's feed style:
big white Montserrat headline + blue pill label, dark gradient at the bottom, text kept below
the face and inside the Reels / profile-grid safe zones.

usage: make_reel_cover.py frame.png fontsdir out.png [safe_zone_mask.jpg]
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, FONTS, OUT = sys.argv[1:4]
MASK = sys.argv[4] if len(sys.argv) > 4 else None
W, H = 1080, 1920
BLUE = (59, 151, 241)
# overridable per cover: COVER_LINES="A|B|C" COVER_LABEL=... COVER_SIZE=118 COVER_Y0=1140
LINES = os.environ.get("COVER_LINES", "ТҮТІЛГЕН|ПАЛЬТО").split("|")
LABEL = os.environ.get("COVER_LABEL", "ЖАҢА КҮЙІНЕ КЕЛДІ")
SIZE = int(os.environ.get("COVER_SIZE", "118"))
LX, Y0 = int(os.environ.get("COVER_LX", "100")), int(os.environ.get("COVER_Y0", "1140"))

img = Image.open(SRC).convert("RGB").resize((W, H), Image.LANCZOS)
# natural colour, slight lift like the reel
img = Image.eval(img, lambda v: min(255, int((v - 128) * 1.05 + 128)))

grad = Image.new("L", (1, H), 0)
for y in range(H):
    g0 = int(os.environ.get("COVER_GRAD_START", "900"))
    t = max(0.0, (y - g0) / (H - g0))
    grad.putpixel((0, y), int(220 * min(1.0, t * float(os.environ.get("COVER_GRAD_GAIN", "1.4"))) ** 1.2))
TOP = os.environ.get("COVER_TOP") == "1"   # dark gradient from the top instead of the bottom
if TOP:
    grad = Image.new("L", (1, H), 0)
    for y in range(H):
        t = max(0.0, 1 - y / 760)
        grad.putpixel((0, y), int(225 * min(1.0, t * 1.3) ** 1.2))
DARK = os.environ.get("COVER_DARK") == "1"   # navy text on a light background, no gradient
if not DARK:
    img = Image.composite(Image.new("RGB", (W, H), (8, 18, 30)), img, grad.resize((W, H)))

big = ImageFont.truetype(f"{FONTS}/" + os.environ.get("COVER_FONT", "M800.ttf"), SIZE)
pill_f = ImageFont.truetype(f"{FONTS}/M700.ttf", 44)
boxes = []


SQUEEZE = float(os.environ.get("COVER_SQUEEZE", "1"))  # <1 narrows the headline to fit a bigger size


def shadow_text(xy, text, font):
    global img
    LW = W * 2  # wide canvas so a long line is not clipped before squeezing
    layer = Image.new("RGBA", (LW, H), (0, 0, 0, 0))
    glow = (255, 255, 255, 200) if DARK else (0, 0, 0, 160)
    ImageDraw.Draw(layer).text((xy[0] + 3, xy[1] + 6), text, font=font, fill=glow)
    layer = layer.filter(ImageFilter.GaussianBlur(9))
    d = ImageDraw.Draw(layer)
    d.text(xy, text, font=font, fill=(14, 42, 71) if DARK else "white")
    b = d.textbbox(xy, text, font=font)
    if SQUEEZE != 1:
        nw = round(LW * SQUEEZE)
        squeezed = layer.resize((nw, H), Image.LANCZOS)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        off = round(xy[0] - xy[0] * SQUEEZE)
        layer.paste(squeezed, (off, 0))
        b = (b[0], b[1], round(off + b[2] * SQUEEZE), b[3])
    layer = layer.crop((0, 0, W, H))
    base = img.convert("RGBA")
    base.alpha_composite(layer)
    img = base.convert("RGB")
    boxes.append(b)


y = Y0
for ln in LINES:
    shadow_text((LX, y), ln, big)
    y += int(SIZE * float(os.environ.get("COVER_STEP", "1.085")))

d = ImageDraw.Draw(img)
bx = d.textbbox((0, 0), LABEL or " ", font=pill_f)
tw, th = bx[2] - bx[0], bx[3] - bx[1]
px, py = 32, 20
top = y + 24
box = (LX, top, LX + tw + 2 * px, top + th + 2 * py)
if LABEL:
    d.rounded_rectangle(box, radius=18, fill=BLUE)
    d.text((LX + px - bx[0], top + py - bx[1]), LABEL, font=pill_f, fill="white")
    boxes.append(box)

# optional blue rounded frame around one word of the first line, e.g. COVER_FRAME_WORD=ПАЛЬТОҢЫЗ
FW = os.environ.get("COVER_FRAME_WORD")
if FW and FW in LINES[0]:
    pre = LINES[0][:LINES[0].index(FW)]
    x0 = LX + big.getlength(pre) * SQUEEZE
    x1 = LX + big.getlength(pre + FW) * SQUEEZE
    b0 = boxes[0]
    pad = int(SIZE * 0.2)
    fr = (round(x0 - pad), b0[1] - pad, round(x1 + pad), b0[3] + pad)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(fr, radius=int(SIZE * 0.28), outline=BLUE, width=max(5, SIZE // 12))
    boxes.append(fr)

if MASK:
    m = Image.open(MASK).convert("L").resize((W, H), Image.NEAREST)
    for b in boxes:
        ok = b[2] < W and b[3] < H and all(m.getpixel((x, yy)) > 245 for x in (b[0], b[2]) for yy in (b[1], b[3]))
        print("box", b, "OK" if ok else "OUTSIDE SAFE ZONE")

img.save(OUT)
print(OUT, img.size)
