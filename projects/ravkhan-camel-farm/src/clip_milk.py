# -*- coding: utf-8 -*-
"""Short reel "milk": two moments cut from the finished vertical reel (subtitles and mark already in it).

usage: python3 clip_milk.py   (after build.py) -> ../out/milk_reel.mp4
A: "we'll drink camel milk, bismillah" + pouring and the cup; B: asking the friend, his answer.
The title is not on it yet: the user will give the text.
"""
import os, subprocess

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = [(63.8, 71.4), (78.8, 92.4)]

fc = []
for i, (a, b) in enumerate(PARTS):
    d = b - a
    fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}]")
    fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.08,afade=t=out:st={d - 0.12:.2f}:d=0.12[a{i}]")
fc.append("".join(f"[v{i}][a{i}]" for i in range(len(PARTS))) + f"concat=n={len(PARTS)}:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{PROJ}/out/camel_farm_final.mp4",
                "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-r", "30", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", f"{PROJ}/out/milk_reel.mp4"], check=True)
