#!/usr/bin/env python3
"""Обложка «Цены на бензин в Медине». python3 cover.py <кадр.png> <out.jpg>
Карточка цен стоит на месте старых голубых цифр и закрывает их."""
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
YEL, GRN, WHITE = (255, 216, 77), (108, 240, 168), (255, 255, 255)
CARD, HEAD = (16, 58, 42), (108, 184, 63)

img = Image.open(sys.argv[1]).convert("RGB").resize((W, H))
# затемнение неба сверху под заголовок
sh = Image.new("L", (1, H))
for y in range(H):
    sh.putpixel((0, y), int(150 * max(0, 1 - y / 760)))
img = Image.composite(Image.new("RGB", (W, H)), img, sh.resize((W, H)))
d = ImageDraw.Draw(img, "RGBA")
F = lambda p, n: ImageFont.truetype(p, n)

def ctext(t, y, size, fill, font=BLACK):
    f = F(font, size); x = (W - d.textlength(t, font=f)) / 2
    d.text((x + 4, y + 5), t, font=f, fill=(0, 0, 0, 200))
    d.text((x, y), t, font=f, fill=fill, stroke_width=3, stroke_fill=(0, 0, 0))

y = 290
for t, c in [("СКОЛЬКО СТОИТ", WHITE), ("БЕНЗИН", YEL), ("В САУДИИ?", WHITE)]:
    ctext(t, y, 100, c); y += 108

# карточка: закрывает старые цифры (≈522–943 × 630–954)
X1, Y1, X2, Y2 = 470, 610, 1010, 1060
d.rounded_rectangle([X1, Y1, X2, Y2], 36, fill=CARD + (245,))
d.rounded_rectangle([X1, Y1, X2, Y1 + 78], 36, fill=HEAD)
d.rectangle([X1, Y1 + 40, X2, Y1 + 78], fill=HEAD)
d.text((X1 + 30, Y1 + 20), "ЦЕНЫ · МЕДИНА · ARAMCO", font=F(BOLD, 34), fill=(16, 20, 26))
rows = [("95", "2,33", "≈53,6 ₽"), ("91", "2,18", "≈50,1 ₽"), ("ДТ", "1,79", "≈41,2 ₽")]
for k, (lab, sar, rub) in enumerate(rows):
    yy = Y1 + 110 + k * 100
    if lab == "ДТ":
        d.rounded_rectangle([X1 + 12, yy - 14, X2 - 12, yy + 80], 24, fill=HEAD + (90,))
    d.text((X1 + 30, yy), lab, font=F(BLACK, 62), fill=YEL)
    d.text((X1 + 140, yy), sar, font=F(BLACK, 62), fill=WHITE)
    d.text((X1 + 140 + d.textlength(sar, font=F(BLACK, 62)) + 8, yy + 30), "SAR", font=F(BOLD, 26), fill=(200, 200, 200))
    f = F(BLACK, 44); d.text((X2 - 28 - d.textlength(rub, font=f), yy + 12), rub, font=f, fill=GRN)
d.text((X1 + 30, Y2 - 52), "в рублях, курс 23 ₽ за риал", font=F(BOLD, 28), fill=(200, 200, 200))

# плашка внизу (в пределах сетки 3:4)
pt = "МЕДИНА · ДЕКАБРЬ 2026"; pf = F(BOLD, 40); pw = d.textlength(pt, font=pf) + 60
d.rounded_rectangle([(W - pw) / 2, 1480, (W + pw) / 2, 1552], 36, fill=(20, 22, 26, 235))
d.text(((W - pw) / 2 + 30, 1492), pt, font=pf, fill=(230, 230, 230))
img.save(sys.argv[2], quality=95, subsampling=0)
