# -*- coding: utf-8 -*-
"""Bright title options for the milk reel: stills for the user to choose from.

usage: python3 milk_title_variants.py  -> ../milk_title_variants.jpg (needs ../out/milk_reel.mp4)
Fonts: Montserrat, Unbounded, Oswald (OFL, Cyrillic + Latin subsets in ../fonts).
"""
import base64, os, subprocess
from PIL import Image, ImageDraw, ImageFont

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = f"{PROJ}/build"
os.makedirs(BUILD, exist_ok=True)

css = ""
for fam, f, w in (("M", "montserrat", 900), ("U", "unbounded", 800), ("O", "oswald", 700)):
    for suf, name in (("", f), ("L", f + "-lat")):
        b = base64.b64encode(open(f"{PROJ}/fonts/{name}.woff2", "rb").read()).decode()
        css += f"@font-face{{font-family:{fam}{suf};src:url(data:font/woff2;base64,{b});font-weight:{w}}}"
M, U, O = "font-family:M,ML;font-weight:900", "font-family:U,UL;font-weight:800", "font-family:O,OL;font-weight:700"
SH = "text-shadow:0 4px 18px rgba(0,0,0,.55),0 2px 4px rgba(0,0,0,.6)"


def box(text, font, size, bg, fg, pad="6px 30px 14px", extra=""):
    return f'<div style="{font};font-size:{size}px;line-height:1.15;background:{bg};color:{fg};padding:{pad};{extra}">{text}</div>'


V = [
    ("1 · Жёлтый удар",
     box("ЭСПРЕССО", M, 112, "#ffd400", "#111") + box("ИЛИ", M, 54, "#111", "#fff", "4px 26px 8px")
     + box("ВЕРБЛЮЖЬЕ", M, 100, "#fff", "#111") + box("МОЛОКО?", M, 124, "#ffd400", "#111")),
    ("2 · Оранжевый закат",
     f'<div style="{O};font-size:150px;line-height:1.18;color:#fff;{SH}">ЭСПРЕССО</div>'
     f'<div style="{O};font-size:76px;line-height:1.25;color:#ffb020;{SH}">ИЛИ ВЕРБЛЮЖЬЕ</div>'
     + box("МОЛОКО?", O, 176, "#ff5a1f", "#fff", "0 34px 8px", "margin-top:14px")),
    ("3 · Неон",
     f'<div style="{U};font-size:96px;line-height:1.3;color:#fff;{SH}">Эспрессо</div>'
     f'<div style="{U};font-size:56px;line-height:1.5;color:#fff;{SH}">или верблюжье</div>'
     f'<div style="{U};font-size:126px;line-height:1.25;color:#c8ff2e;{SH}">молоко?</div>'),
    ("4 · Битва: кофе против молока",
     box("ЭСПРЕССО", M, 108, "#6b3a1f", "#fff", "10px 0 18px", "width:920px;text-align:center;border-radius:28px 28px 0 0")
     + box("ИЛИ", M, 50, "#ff2d55", "#fff", "4px 34px 10px", "border-radius:60px;margin:-30px 0;z-index:1;position:relative")
     + box("ВЕРБЛЮЖЬЕ<br>МОЛОКО?", M, 100, "#fff", "#111", "40px 0 22px", "width:920px;text-align:center;border-radius:0 0 28px 28px")),
]

frame = f"{BUILD}/milk_frame.png"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "79.6", "-i", f"{PROJ}/out/camel_farm_final.mp4",
                "-frames:v", "1", frame], check=True)
import json
spec = [dict(name=f"{BUILD}/mv_{i}.png", w=1080, h=640,
             html=f'<style>{css}</style><div style="width:1080px;height:640px;display:flex;flex-direction:column;'
                  f'align-items:center;justify-content:center;white-space:nowrap">{h}</div>')
        for i, (_, h) in enumerate(V)]
json.dump(spec, open(f"{BUILD}/mv.json", "w"), ensure_ascii=False)
subprocess.run(["node", f"{PROJ}/src/graphics.js", f"{BUILD}/mv.json"], check=True)

label = ImageFont.truetype(f"{PROJ}/../elmira-waqf/fonts/Lora-600.ttf", 30)
sheet = Image.new("RGB", (4 * 540 + 36, 1020), "#777")
for i, (name, _) in enumerate(V):
    f = Image.open(frame).convert("RGBA")
    f.alpha_composite(Image.open(f"{BUILD}/mv_{i}.png"), (0, 230))
    cell = Image.new("RGB", (540, 1020), "#fff")
    cell.paste(f.convert("RGB").resize((540, 960), Image.LANCZOS), (0, 0))
    ImageDraw.Draw(cell).text((12, 972), name, fill="#111", font=label)
    sheet.paste(cell, (i * 552, 0))
sheet.save(f"{PROJ}/milk_title_variants.jpg", quality=92)
