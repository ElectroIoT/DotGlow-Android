"""YouTube thumbnail from the finished-clock photo:  python thumb.py"""
import os
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

RAW = r"D:\My Project\ElectroIoT\DotGlow-ESP32\Videos"
W, H = 1280, 720
src = Image.open(os.path.join(RAW, "IMG20261210211251.jpg")).convert("RGB")
s = src.width / 1280
# frame the clock (about x 245..945, y 85..420 of a 1280 px wide copy) in the lower two thirds
cw = 940 * s; ch = cw * H / W; cx, top = 600 * s, -105 * s
box = (cx - cw / 2, top, cx + cw / 2, top + ch)
pad = int(max(0, -box[1])) + 1
canvas = Image.new("RGB", (src.width, src.height + pad))
canvas.paste(src.crop((0, 0, src.width, pad)).transpose(Image.FLIP_TOP_BOTTOM), (0, 0)); canvas.paste(src, (0, pad))
im = canvas.crop((int(box[0]), int(box[1] + pad), int(box[2]), int(box[3] + pad))).resize((W, H), Image.LANCZOS)
im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.25)).enhance(1.12)

# glow from the red LEDs
r, g, b = im.split()
red = ImageChops.subtract(r, g).point(lambda v: 255 if v > 90 else 0)
glow = Image.composite(Image.new("RGB", (W, H), (255, 30, 20)), Image.new("RGB", (W, H), 0), red)
im = ImageChops.screen(im, glow.filter(ImageFilter.GaussianBlur(16)))

# dark top and bottom for the text
shade = Image.new("L", (1, H))
for y in range(H):
    shade.putpixel((0, y), int(max(245 * max(0, 1 - y / 330) ** 0.6, 235 * max(0, (y - 560) / 160) ** 0.7)))
im = Image.composite(Image.new("RGB", (W, H), (6, 6, 10)), im, shade.resize((W, H)))

d = ImageDraw.Draw(im)
def font(n, z): return ImageFont.truetype("C:/Windows/Fonts/" + n, z)
def big(text, y, size, fill):
    f = font("impact.ttf", size)
    while f.getlength(text) > W - 80: size -= 4; f = font("impact.ttf", size)
    d.text(((W - f.getlength(text)) / 2, y), text, font=f, fill=fill, stroke_width=6, stroke_fill=(0, 0, 0))
big("I BUILT THIS CLOCK", 8, 150, (255, 255, 255))
big("PHONE CONTROLLED • MY OWN PCB", 184, 64, (255, 214, 60))
f = font("segoeuib.ttf", 34); x = 40
for t in ("ESP32-S3", "ALARMS + TIMER", "OPEN SOURCE"):
    w = f.getlength(t) + 48
    d.rounded_rectangle((x, 632, x + w, 698), 33, fill=(225, 32, 40)); d.text((x + 24, 637), t, font=f, fill="white"); x += w + 16
d.text((W - 40 - f.getlength("ElectroIoT.in"), 637), "ElectroIoT.in", font=f, fill=(255, 255, 255))
out = os.path.join(RAW, "final", "DotGlow-thumbnail.jpg")
im.save(out, quality=92); print(out, os.path.getsize(out) // 1024, "KB")
