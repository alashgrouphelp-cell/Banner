"""Cover in the account's card style: white rounded card, first line bold, rest medium, dark text,
blue КІІМЧИСТКА label on the card's bottom edge. Photo is cropped to 9:16 (no stretching).

usage: make_card_cover.py photo fontsdir out.png "bold line|regular line|..." [card_centre_y]
"""
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, FONTS, OUT, TEXT = sys.argv[1:5]
CY = int(sys.argv[5]) if len(sys.argv) > 5 else 1080
W, H = 1080, 1920
NAVY, BLUE = (20, 22, 30), (59, 151, 241)

im = Image.open(SRC).convert("RGB")
w, h = im.size
if w / h > 9 / 16:
    nw = round(h * 9 / 16); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
else:
    nh = round(w * 16 / 9); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
img = im.resize((W, H), Image.LANCZOS).convert("RGBA")

bold = ImageFont.truetype(f"{FONTS}/M700.ttf", 66)
reg = ImageFont.truetype(f"{FONTS}/M500.ttf", 60)
pillf = ImageFont.truetype(f"{FONTS}/M700.ttf", 40)
lines = [(t, bold if i == 0 else reg) for i, t in enumerate(TEXT.split("|"))]
gap = 16
hs = [f.getbbox(t)[3] - f.getbbox(t)[1] for t, f in lines]
tw = max(f.getlength(t) for t, f in lines)
padx, pady = 64, 58
cw = int(tw + 2 * padx)
ch = int(sum(hs) + gap * (len(lines) - 1) + 2 * pady + 18)
cx = 540
x0, y0 = cx - cw // 2, CY - ch // 2

sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 10, x0 + cw, y0 + ch + 10), 48, fill=(0, 0, 0, 90))
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
d = ImageDraw.Draw(img)
d.rounded_rectangle((x0, y0, x0 + cw, y0 + ch), 48, fill=(255, 255, 255, 255))
y = y0 + pady - 4
for (t, f), hh in zip(lines, hs):
    bb = f.getbbox(t)
    d.text((cx - f.getlength(t) / 2, y - bb[1]), t, font=f, fill=NAVY)
    y += hh + gap + (6 if f is bold else 0)
lab = "КІІМЧИСТКА"
lw = pillf.getlength(lab)
pw, ph = int(lw + 70), 78
px0, py0 = cx - pw // 2, y0 + ch - ph // 2
d.rounded_rectangle((px0, py0, px0 + pw, py0 + ph), ph // 2, fill=BLUE)
bb = pillf.getbbox(lab)
d.text((cx - lw / 2, py0 + (ph - (bb[3] - bb[1])) / 2 - bb[1]), lab, font=pillf, fill="white")
img.convert("RGB").save(OUT)
print(OUT, "card", x0, y0, cw, ch)
