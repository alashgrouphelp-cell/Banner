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
    t = max(0.0, (y - 950) / (H - 950))
    grad.putpixel((0, y), int(215 * min(1.0, t * 1.35) ** 1.15))
shade = Image.new("RGB", (W, H), (8, 18, 30))
img = Image.composite(shade, img, grad.resize((W, H)))

d = ImageDraw.Draw(img)
big = ImageFont.truetype(f"{FONTS}/M700.ttf", 92)
pill_f = ImageFont.truetype(f"{FONTS}/M600.ttf", 40)

LX = 70
lines = ["КИІМІҢІЗДІ", "KIIMCHISTKA-ҒА"]


def shadow_text(xy, text, font):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((xy[0] + 3, xy[1] + 5), text, font=font, fill=(0, 0, 0, 150))
    layer = layer.filter(ImageFilter.GaussianBlur(8))
    img.paste(layer, (0, 0), layer)
    ImageDraw.Draw(img).text(xy, text, font=font, fill="white")


y = 1250
for ln in lines:
    shadow_text((LX, y), ln, big)
    y += 108

# blue pill label, like the existing feed covers
label = "СЕНІП ТАПСЫРЫҢЫЗ"
bx = d.textbbox((0, 0), label, font=pill_f)
tw, th = bx[2] - bx[0], bx[3] - bx[1]
px, py = 30, 18
top = y + 22
d = ImageDraw.Draw(img)
d.rounded_rectangle((LX, top, LX + tw + 2 * px, top + th + 2 * py), radius=16, fill=BLUE)
d.text((LX + px - bx[0], top + py - bx[1]), label, font=pill_f, fill="white")

img.save(OUT, quality=95)
print(OUT, img.size, "text bottom:", top + th + 2 * py)
