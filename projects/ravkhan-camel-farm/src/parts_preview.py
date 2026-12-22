# -*- coding: utf-8 -*-
"""Stills for parts 1 and 2 of the farm video in the yellow style, for approval before building.

usage: SRC=/path/to/source.mp4 python3 parts_preview.py  -> ../parts_preview.jpg
(after clip_milk.py, which writes build/mark_yellow.png)
"""
import base64, json, os, subprocess
from PIL import Image, ImageDraw, ImageFont
from build import GRADE

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = f"{PROJ}/build"
PARTS = {1: (0.0, 43.4), 2: (44.0, 78.6)}        # source seconds
css = ""
for fam, f in (("M", "montserrat"), ("ML", "montserrat-lat")):
    b = base64.b64encode(open(f"{PROJ}/fonts/{f}.woff2", "rb").read()).decode()
    css += f"@font-face{{font-family:{fam};src:url(data:font/woff2;base64,{b});font-weight:900}}"
Y, K, Wh = "#ffd400", "#111", "#fff"
F = "font-family:M,ML;font-weight:900;white-space:nowrap;display:flex;align-items:center;justify-content:center"


def box(text, size, bg, fg, w=None, h=None, extra=""):
    dim = (f"width:{w}px;" if w else "") + (f"height:{h}px;" if h else "padding:10px 30px 16px;")
    return f'<div style="{F};{dim}font-size:{size}px;background:{bg};color:{fg};{extra}">{text}</div>'


def page(h, inner):
    return (f'<style>{css}</style><div style="width:1080px;height:{h}px;display:flex;flex-direction:column;'
            f'align-items:center;justify-content:center">{inner}</div>')


def sign(a, b, extra):
    return page(760, a + b + box(extra, 46, K, Wh)
                + box("ПОДПИСЫВАЙСЯ", 80, Y, K, extra="margin-top:56px;border-radius:70px;padding:22px 50px 30px")
                + box("@ravkhan_ksa", 44, K, Y, extra="margin-top:18px"))


# part 1 title: solid blocks that also hide the purple plates burnt into the source
pages = {
    "t1": (300, page(300, box("ВЕРБЛЮЖЬЯ ФЕРМА", 74, Y, K, 920, 150) + box("ПОД МЕДИНОЙ", 70, Wh, K, 920, 128))),
    "b1": (200, page(200, box("РАЧIА МАДИНАЯЛДА", 66, Y, K, 920, 184))),
    "t2": (640, page(640, box("СВЕЖЕЕ", 112, Y, K) + box("ВЕРБЛЮЖЬЕ", 100, Wh, K) + box("МОЛОКО", 124, Y, K))),
    "e1": (760, page(760, box("ПОДПИСЫВАЙСЯ", 80, Y, K, extra="border-radius:70px;padding:22px 50px 30px") + box("@ravkhan_ksa", 44, K, Y, extra="margin-top:18px"))),
    "e2": (760, sign(box("ЭСПРЕССО", 100, Wh, K), box("ИЛИ МОЛОКО?", 96, Y, K), "смотри в следующем ролике")),
}
json.dump([dict(name=f"{BUILD}/pp_{k}.png", w=1080, h=h, html=html) for k, (h, html) in pages.items()],
          open(f"{BUILD}/pp.json", "w"), ensure_ascii=False)
subprocess.run(["node", f"{PROJ}/src/graphics.js", f"{BUILD}/pp.json"], check=True)


def still(t, overlays):
    p = f"{BUILD}/pp_frame.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", os.environ["SRC"], "-frames:v", "1",
                    "-vf", GRADE, "-update", "1", p], check=True)
    f = Image.open(p).convert("RGBA")
    for name, y in overlays:
        f.alpha_composite(Image.open(f"{BUILD}/pp_{name}.png"), (0, y))
    m = Image.open(f"{BUILD}/mark_yellow.png").convert("RGBA")
    f.alpha_composite(m, (1080 - m.width - 44, 1920 - m.height - 44))
    return f.convert("RGB")


V = [("Часть 1 · начало", still(1.0, [("t1", 368), ("b1", 1277)])),
     ("Часть 1 · конец", still(PARTS[1][1] - 0.05, [("e1", 420)])),
     ("Часть 2 · начало", still(PARTS[2][0] + 1.0, [("t2", 230)])),
     ("Часть 2 · конец", still(PARTS[2][1] - 0.05, [("e2", 420)]))]
label = ImageFont.truetype(f"{PROJ}/../elmira-waqf/fonts/Lora-600.ttf", 30)
sheet = Image.new("RGB", (4 * 540 + 36, 1020), "#777")
for i, (name, img) in enumerate(V):
    cell = Image.new("RGB", (540, 1020), "#fff")
    cell.paste(img.resize((540, 960), Image.LANCZOS), (0, 0))
    ImageDraw.Draw(cell).text((12, 972), name, fill="#111", font=label)
    sheet.paste(cell, (i * 552, 0))
sheet.save(f"{PROJ}/parts_preview.jpg", quality=92)
