# -*- coding: utf-8 -*-
"""Short reel "milk" for Instagram: two moments of the farm reel, yellow title, yellow mark.

usage: LOGO_ALPHA=0 OUT_NAME=camel_farm_nologo.mp4 SRC=... python3 build.py   (base: subtitles, no mark)
       python3 clip_milk.py   -> ../out/milk_reel.mp4
A: "we'll drink camel milk, bismillah" + pouring and the cup; B: asking the friend, his answer.
Title (approved variant 1, "yellow sign") for the first 7 s; the RAVKHAN_KSA mark in yellow,
no background, whole clip.
"""
import os, subprocess, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
BUILD = f"{PROJ}/build"
PARTS = [(63.8, 71.4), (78.8, 92.4)]
TITLE_END = 7.0
YELLOW = (255, 212, 0)

subprocess.run([sys.executable, f"{HERE}/milk_title_variants.py"], check=True)   # -> build/mv_0.png
alpha = Image.open(f"{PROJ}/assets/logo_ravkhan_ksa_white.png").getchannel("A")  # user's logo shape
mark = Image.new("RGBA", alpha.size, YELLOW + (0,))
mark.putalpha(alpha)
W, H = 150, round(150 * alpha.height / alpha.width / 2) * 2
mark.resize((W, H), Image.LANCZOS).save(f"{BUILD}/mark_yellow.png")

fc = []
for i, (a, b) in enumerate(PARTS):
    d = b - a
    fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}]")
    fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.08,afade=t=out:st={d - 0.12:.2f}:d=0.12[a{i}]")
fc.append("".join(f"[v{i}][a{i}]" for i in range(len(PARTS))) + f"concat=n={len(PARTS)}:v=1:a=1[v][a]")
fc.append(f"[1:v]format=rgba,fade=t=out:st={TITLE_END - 0.25}:d=0.25:alpha=1[t]")
fc.append("[v][t]overlay=0:480:eof_action=pass:format=auto[vt]")
fc.append("[vt][2:v]overlay=W-w-44:H-h-44:format=auto,format=yuv420p[vout]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{PROJ}/out/camel_farm_nologo.mp4",
                "-loop", "1", "-framerate", "30", "-t", str(TITLE_END), "-i", f"{BUILD}/mv_0.png",
                "-i", f"{BUILD}/mark_yellow.png",
                "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-r", "30", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", f"{PROJ}/out/milk_reel.mp4"], check=True)
