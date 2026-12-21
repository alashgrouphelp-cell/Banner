"""Story banner for kiimchistka: 1080x1920, text kept out of the story UI zones (top/bottom ~250px)."""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, FONTS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = 1080, 1920
BLUE = (59, 151, 241)

photo = Image.open(SRC).convert("RGB")
s = max(W / photo.width, H / photo.height)
photo = photo.resize((round(photo.width * s), round(photo.height * s)), Image.LANCZOS)
x0, y0 = (photo.width - W) // 2, (photo.height - H) // 2
img = photo.crop((x0, y0, x0 + W, y0 + H))

# dark gradient on the lower part for legibility
grad = Image.new("L", (1, H), 0)
for y in range(H):
    t = max(0.0, (y - 950) / (H - 950))
    grad.putpixel((0, y), int(225 * min(1.0, t * 1.3) ** 1.1))
img = Image.composite(Image.new("RGB", (W, H), (8, 18, 30)), img, grad.resize((W, H)))

big = ImageFont.truetype(f"{FONTS}/M700.ttf", 84)
pill_f = ImageFont.truetype(f"{FONTS}/M600.ttf", 42)
addr_f = ImageFont.truetype(f"{FONTS}/M600.ttf", 36)
LX = 80


def shadow_text(xy, text, font):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((xy[0] + 3, xy[1] + 5), text, font=font, fill=(0, 0, 0, 160))
    img.paste(layer.filter(ImageFilter.GaussianBlur(8)), (0, 0), layer.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(img).text(xy, text, font=font, fill="white")


y = 1240
for ln in ["КИІМДЕРІҢІЗДІ", "KIIMCHISTKA-ҒА"]:
    shadow_text((LX, y), ln, big)
    y += 100

d = ImageDraw.Draw(img)
label = "СЕНІП ТАПСЫРЫҢЫЗ!"
bx = d.textbbox((0, 0), label, font=pill_f)
tw, th = bx[2] - bx[0], bx[3] - bx[1]
px, py = 32, 20
top = y + 22
d.rounded_rectangle((LX, top, LX + tw + 2 * px, top + th + 2 * py), radius=18, fill=BLUE)
d.text((LX + px - bx[0], top + py - bx[1]), label, font=pill_f, fill="white")

# address line with a drawn map pin
ay = top + th + 2 * py + 40
pin_x, pin_r = LX + 16, 15
d.ellipse((pin_x - pin_r, ay, pin_x + pin_r, ay + 2 * pin_r), fill=BLUE)
d.polygon([(pin_x - 13, ay + pin_r + 8), (pin_x + 13, ay + pin_r + 8), (pin_x, ay + 2 * pin_r + 18)], fill=BLUE)
d.ellipse((pin_x - 6, ay + pin_r - 6, pin_x + 6, ay + pin_r + 6), fill="white")
addr = "Шымкент, Шаяхметов көшесі, 3/2"
ab = d.textbbox((0, 0), addr, font=addr_f)
d.text((LX + 48 - ab[0], ay + pin_r + 4 - (ab[3] - ab[1]) // 2 - ab[1]), addr, font=addr_f, fill="white")

img.save(OUT, quality=95)
print(OUT, "text bottom:", ay + 2 * pin_r + 18, "addr right:", LX + 48 + ab[2] - ab[0])
