# -*- coding: utf-8 -*-
"""Title of the milk reel in the approved light "cinema" style.

usage: python3 milk_title.py  -> ../build/milk_title.png (1080x340, text on transparent)
The blurred 85% white band under it is made by whoever composes the frame.
"""
import json, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(os.path.dirname(HERE), "build")
W, H = 1080, 340
TITLE = ("Эспрессо или", "верблюжье молоко?")

line = '<div style="width:860px;height:1.5px;background:#111"></div>'
text = "".join(f'<div style="font-family:Lora;font-weight:400;color:#111;font-size:58px;letter-spacing:7px;'
               f'text-transform:uppercase;line-height:1.35">{t}</div>' for t in TITLE)
html = (f'<div style="width:{W}px;height:{H}px;display:flex;flex-direction:column;align-items:center;'
        f'justify-content:center">{line}<div style="height:24px"></div>{text}'
        f'<div style="height:24px"></div>{line}</div>')

os.makedirs(BUILD, exist_ok=True)
spec = f"{BUILD}/milk_title.json"
json.dump([dict(name=f"{BUILD}/milk_title.png", w=W, h=H, html=html)], open(spec, "w"), ensure_ascii=False)
subprocess.run(["node", f"{HERE}/graphics.js", spec], check=True)
