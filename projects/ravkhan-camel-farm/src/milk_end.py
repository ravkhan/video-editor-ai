# -*- coding: utf-8 -*-
"""End sign of the milk reel: question + subscribe, in the yellow title style.

usage: python3 milk_end.py (after clip_milk.py) -> ../build/milk_end.png and ../milk_end_preview.jpg
"""
import base64, json, os, subprocess
from PIL import Image

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = f"{PROJ}/build"
css = ""
for fam, f in (("M", "montserrat"), ("ML", "montserrat-lat")):
    b = base64.b64encode(open(f"{PROJ}/fonts/{f}.woff2", "rb").read()).decode()
    css += f"@font-face{{font-family:{fam};src:url(data:font/woff2;base64,{b});font-weight:900}}"


def box(text, size, bg, fg, extra=""):
    return (f'<div style="font-family:M,ML;font-weight:900;font-size:{size}px;line-height:1.15;background:{bg};'
            f'color:{fg};padding:6px 30px 14px;{extra}">{text}</div>')


html = (box("А ТЫ БЫ", 100, "#fff", "#111") + box("ПОПРОБОВАЛ?", 100, "#ffd400", "#111")
        + box("напиши в комментариях", 48, "#111", "#fff")
        + box("ПОДПИСЫВАЙСЯ", 80, "#ffd400", "#111", "margin-top:56px;border-radius:70px;padding:22px 50px 30px")
        + box("@ravkhan_ksa", 44, "#111", "#ffd400", "margin-top:18px"))
json.dump([dict(name=f"{BUILD}/milk_end.png", w=1080, h=760,
                html=f'<style>{css}</style><div style="width:1080px;height:760px;display:flex;flex-direction:column;'
                     f'align-items:center;justify-content:center;white-space:nowrap">{html}</div>')],
          open(f"{BUILD}/milk_end.json", "w"), ensure_ascii=False)
subprocess.run(["node", f"{PROJ}/src/graphics.js", f"{BUILD}/milk_end.json"], check=True)

last = f"{BUILD}/milk_last.png"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.05", "-i", f"{PROJ}/out/milk_reel.mp4",
                "-frames:v", "1", "-update", "1", last], check=True)
f = Image.open(last).convert("RGBA")
f.alpha_composite(Image.open(f"{BUILD}/milk_end.png"), (0, 420))
f.convert("RGB").resize((720, 1280), Image.LANCZOS).save(f"{PROJ}/milk_end_preview.jpg", quality=92)
