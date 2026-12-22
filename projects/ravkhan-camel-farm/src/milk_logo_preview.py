# -*- coding: utf-8 -*-
"""Stills: milk reel with title 1 and the mark in the same yellow, two ways.

usage: python3 milk_logo_preview.py (after milk_title_variants.py) -> ../milk_logo_preview.jpg
The logo's shape is the user's file, only recoloured.
"""
import os
from PIL import Image, ImageDraw, ImageFont

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YELLOW, INK = (255, 212, 0), (17, 17, 17)
alpha = Image.open(f"{PROJ}/assets/logo_ravkhan_ksa_white.png").getchannel("A")


def mark(color, width):
    m = Image.new("RGBA", alpha.size, color + (0,))
    m.putalpha(alpha)
    h = round(width * alpha.height / alpha.width / 2) * 2
    return m.resize((width, h), Image.LANCZOS)


def lines(f):     # yellow letters straight on the video, where the white mark was
    m = mark(YELLOW, 150)
    f.alpha_composite(m, (1080 - m.width - 44, 1920 - m.height - 44))


def sign(f):      # a yellow plate like the title, black mark on it
    m = mark(INK, 190)
    x, y = 1080 - 230 - 34, 1920 - (m.height + 36) - 34
    ImageDraw.Draw(f).rectangle((x, y, x + 229, y + m.height + 35), fill=YELLOW)
    f.alpha_composite(m, (x + 20, y + 18))


V = [("А · жёлтые буквы", lines), ("Б · жёлтая вывеска", sign)]
label = ImageFont.truetype(f"{PROJ}/../elmira-waqf/fonts/Lora-600.ttf", 30)
sheet = Image.new("RGB", (2 * 540 + 12, 1360), "#777")
for i, (name, draw) in enumerate(V):
    f = Image.open(f"{PROJ}/build/milk_frame.png").convert("RGBA")
    f.alpha_composite(Image.open(f"{PROJ}/build/mv_0.png"), (0, 230))
    draw(f)
    cell = Image.new("RGB", (540, 1360), "#fff")
    cell.paste(f.convert("RGB").resize((540, 960), Image.LANCZOS), (0, 0))
    cell.paste(f.convert("RGB").crop((1080 - 360, 1920 - 234, 1080, 1920)).resize((540, 351), Image.LANCZOS), (0, 964))
    ImageDraw.Draw(cell).text((12, 1320), name, fill="#111", font=label)
    sheet.paste(cell, (i * 552, 0))
sheet.save(f"{PROJ}/milk_logo_preview.jpg", quality=92)
