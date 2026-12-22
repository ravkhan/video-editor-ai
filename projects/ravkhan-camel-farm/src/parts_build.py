# -*- coding: utf-8 -*-
"""Parts 1 and 2 of the farm video for Instagram, approved yellow style.

usage: PLATE=none LOGO_ALPHA=0 OUT_NAME=camel_farm_plain.mp4 SRC=... python3 build.py
       python3 parts_build.py   (after clip_milk.py and parts_preview.py, which write the PNGs)
       -> ../out/part1_reel.mp4, ../out/part2_reel.mp4
Title over the start, 2.5 s held last frame with the subscribe sign, yellow mark throughout.
"""
import os, subprocess

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = f"{PROJ}/build"
HOLD = 2.5
# source seconds, title overlays (png, y), title length, fade it out, end sign
PARTS = {
    1: ((0.0, 43.4), [("t1", 368), ("b1", 1277)], 3.55, False, "e1"),   # title hides the burnt-in plates
    2: ((44.0, 78.6), [("t2", 480)], 3.5, True, "e2"),
}

for n, ((a, b), titles, tlen, fade, end) in PARTS.items():
    d = b - a
    ins = ["-i", f"{PROJ}/out/camel_farm_plain.mp4", "-i", f"{BUILD}/mark_yellow.png"]
    fc = [f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={HOLD}[v0]"]
    last, k = "v0", 2
    for name, y in titles:
        ins += ["-loop", "1", "-framerate", "30", "-t", str(tlen), "-i", f"{BUILD}/pp_{name}.png"]
        f = f"fade=t=out:st={tlen - 0.25}:d=0.25:alpha=1," if fade else ""
        fc.append(f"[{k}:v]format=rgba,{f}setpts=PTS-STARTPTS[o{k}]")
        fc.append(f"[{last}][o{k}]overlay=0:{y}:eof_action=pass:format=auto[v{k}]")
        last, k = f"v{k}", k + 1
    ins += ["-loop", "1", "-framerate", "30", "-t", str(HOLD), "-i", f"{BUILD}/pp_{end}.png"]
    fc.append(f"[{k}:v]format=rgba,fade=t=in:st=0:d=0.3:alpha=1,setpts=PTS-STARTPTS+{d:.3f}/TB[s]")
    fc.append(f"[{last}][s]overlay=0:420:eof_action=pass:format=auto[ve]")
    fc.append("[ve][1:v]overlay=W-w-44:H-h-44:format=auto,format=yuv420p[vout]")
    fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st={d - 0.15:.3f}:d=0.15,"
              f"apad,atrim=duration={d + HOLD:.3f}[aout]")
    out = f"{PROJ}/out/part{n}_reel.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc),
                    "-map", "[vout]", "-map", "[aout]", "-t", f"{d + HOLD:.3f}",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-profile:v", "high", "-pix_fmt", "yuv420p",
                    "-r", "30", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)
    print("->", out)
