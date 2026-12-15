import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
cover, out = sys.argv[1], sys.argv[2]; lines = sys.argv[3].split("|"); sub = sys.argv[4]
W, H = 1280, 720
c = Image.open(cover).convert("RGB"); c = c.crop((0, int(sys.argv[5]) if len(sys.argv) > 5 else 0, c.width, c.height))
bg = Image.new("RGB", (W, H), (14, 16, 20))

fg = c.resize((int(H * c.width / c.height), H), Image.LANCZOS)
img = bg.copy(); img.paste(fg, (W - fg.width - 40, 0))
d = ImageDraw.Draw(img)
B = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"; BO = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
YEL = (255, 216, 77); maxw = W - fg.width - 120
y = 150
for i, t in enumerate(lines):
    yel = t.startswith("*"); t = t.lstrip("*"); s = 96
    while d.textlength(t, font=ImageFont.truetype(B, s)) > maxw: s -= 2
    f = ImageFont.truetype(B, s)
    d.text((64, y), t, font=f, fill=YEL if yel else (255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0)); y += int(s * 1.1)
f = ImageFont.truetype(BO, 40); pw = d.textlength(sub, font=f) + 48
d.rounded_rectangle([64, y + 30, 64 + pw, y + 100], 35, fill=YEL)
d.text((88, y + 42), sub, font=f, fill=(20, 20, 20))
img.save(out, quality=95)
