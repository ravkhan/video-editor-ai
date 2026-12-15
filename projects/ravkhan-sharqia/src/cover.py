#!/usr/bin/env python3
"""Обложка 1080×1920. python3 cover.py <кадр.png> <out.jpg>"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
SHIFT = int(os.environ.get("SHIFT", 250))  # опускаем кадр, чтобы вывеска попала в сетку 3:4
BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
YEL = (255, 216, 77)

src = Image.open(sys.argv[1]).convert("RGB").resize((W, H))
bg = src.resize((W, H)).filter(ImageFilter.GaussianBlur(40))
bg = Image.eval(bg, lambda v: int(v * 0.6))
ZOOM = float(os.environ.get("ZOOM", 1.0))   # крупнее вывеска
CX = int(os.environ.get("CX", W // 2))       # центр по горизонтали (в исходном кадре)
img = bg.copy()
zs = src.resize((int(W * ZOOM), int(H * ZOOM)), Image.LANCZOS)
x0 = min(max(int(CX * ZOOM - W / 2), 0), zs.width - W)
img.paste(zs.crop((x0, 0, x0 + W, H - SHIFT)), (0, SHIFT))
# мягкий стык сверху
fade = Image.new("L", (W, 160))
for y in range(160):
    ImageDraw.Draw(fade).line([(0, y), (W, y)], fill=int(255 * (1 - y / 160)))
img.paste(bg.crop((0, SHIFT, W, SHIFT + 160)), (0, SHIFT), fade)

# затемнение снизу под текст
grad = Image.new("L", (1, H))
for y in range(H):
    t = min(max((y - 900) / 420, 0), 1) * (1 - 0.45 * min(max((y - 1600) / 320, 0), 1))
    grad.putpixel((0, y), int(185 * t ** 1.2))
img = Image.composite(Image.new("RGB", (W, H)), img, grad.resize((W, H)))

d = ImageDraw.Draw(img)
def line(text, y, size, fill, font=BLACK, maxw=860):
    f = ImageFont.truetype(font, size)
    while d.textlength(text, font=f) > maxw:
        size -= 2; f = ImageFont.truetype(font, size)
    x = (W - d.textlength(text, font=f)) / 2
    d.text((x + 4, y + 5), text, font=f, fill=(0, 0, 0))
    d.text((x, y), text, font=f, fill=fill, stroke_width=3, stroke_fill=(0, 0, 0))
    return y + int(size * 1.12)

# плашка
pf = ImageFont.truetype(BOLD, 40); pt = "МЕДИНА · 2026"
pw = d.textlength(pt, font=pf) + 56
d.rounded_rectangle([(W - pw) / 2, 1010, (W + pw) / 2, 1076], radius=33, fill=YEL)
d.text(((W - pw) / 2 + 28, 1018), pt, font=pf, fill=(20, 20, 20))

y = 1110
y = line("ГДЕ ВСЕ ПАЛОМНИКИ", y, 96, (255, 255, 255))
y = line("ИЗ РОССИИ И СНГ", y, 96, YEL)
y = line("ПОКУПАЮТ ПОДАРКИ?", y, 96, (255, 255, 255))
line("магазин Шаркия: как найти", y + 26, 50, (235, 235, 235), font=BOLD)
img.save(sys.argv[2], quality=95, subsampling=0)
