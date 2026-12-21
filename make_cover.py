"""Reels cover for kiimchistka: 1080x1920, text kept inside the 3:4 grid-safe zone."""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, FONTS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = 1080, 1920
BLUE = (59, 151, 241)

photo = Image.open(SRC).convert("RGB")
# cover-fit to 1080x1920
s = max(W / photo.width, H / photo.height)
photo = photo.resize((round(photo.width * s), round(photo.height * s)), Image.LANCZOS)
x0 = (photo.width - W) // 2
y0 = (photo.height - H) // 2
img = photo.crop((x0, y0, x0 + W, y0 + H))

# dark gradient on the lower half so white text reads on the bright floor
grad = Image.new("L", (1, H), 0)
for y in range(H):
    t = max(0.0, (y - 700) / (H - 700))
    grad.putpixel((0, y), int(215 * min(1.0, t * 1.35) ** 1.15))
shade = Image.new("RGB", (W, H), (8, 18, 30))
img = Image.composite(shade, img, grad.resize((W, H)))

d = ImageDraw.Draw(img)
big = ImageFont.truetype(f"{FONTS}/M700.ttf", 82)
pill_f = ImageFont.truetype(f"{FONTS}/M600.ttf", 38)

LX = 110
lines = ["КИІМІҢІЗДІ", "KIIMCHISTKA-ҒА"]


def shadow_text(xy, text, font):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((xy[0] + 3, xy[1] + 5), text, font=font, fill=(0, 0, 0, 150))
    layer = layer.filter(ImageFilter.GaussianBlur(8))
    img.paste(layer, (0, 0), layer)
    ImageDraw.Draw(img).text(xy, text, font=font, fill="white")


Y0 = 1000
y = Y0
for ln in lines:
    shadow_text((LX, y), ln, big)
    y += 98

# blue pill label, like the existing feed covers
label = "СЕНІП ТАПСЫРЫҢЫЗ"
bx = d.textbbox((0, 0), label, font=pill_f)
tw, th = bx[2] - bx[0], bx[3] - bx[1]
px, py = 30, 18
top = y + 20
d = ImageDraw.Draw(img)
d.rounded_rectangle((LX, top, LX + tw + 2 * px, top + th + 2 * py), radius=16, fill=BLUE)
d.text((LX + px - bx[0], top + py - bx[1]), label, font=pill_f, fill="white")

# optional: check all text boxes sit inside Instagram's safe zone (white area of a mask image)
if len(sys.argv) > 4:
    mask = Image.open(sys.argv[4]).convert("L").resize((W, H), Image.NEAREST)
    boxes = [d.textbbox((LX, Y0 + i * 98), ln, font=big) for i, ln in enumerate(lines)]
    boxes.append((LX, top, LX + tw + 2 * px, top + th + 2 * py))
    for b in boxes:
        ok = all(mask.getpixel((x, yy)) > 245 for x in (b[0], b[2]) for yy in (b[1], b[3]))
        print("box", b, "OK" if ok else "OUTSIDE SAFE ZONE")
img.save(OUT, quality=95)
print(OUT, img.size, "text bottom:", top + th + 2 * py)
