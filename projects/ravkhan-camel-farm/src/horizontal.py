# -*- coding: utf-8 -*-
"""Horizontal 1920x1080 version for YouTube: the vertical frame in the centre over a blurred copy of itself.

usage: SRC=/path/to/source.mp4 python3 horizontal.py   (after build.py; audio is taken from out/camel_farm.mp4)
       -> ../out/camel_farm_1920x1080.mp4
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import BUILD, OUT, SRC, SUBS, GRADE, TITLE_END, HERE, sh, title_top, title_bot

HW, HH = 1920, 1080
FW = 608                       # vertical frame scaled to 608x1080
FX = (HW - FW) // 2


def subtitle_h(text):
    return dict(w=HW, h=200, html=f"""
<div style="width:{HW}px;height:200px;display:flex;justify-content:center;align-items:center">
 <div style="font-family:Lora;font-weight:600;color:#fffaf0;font-size:58px;line-height:1.2;text-align:center;
   text-shadow:0 2px 3px rgba(0,0,0,.9),0 0 20px rgba(0,0,0,.7),0 0 40px rgba(0,0,0,.5)">{text}</div>
</div>""")


def main():
    d = f"{BUILD}/h"; os.makedirs(d, exist_ok=True)
    specs = []

    def png(name, spec):
        p = f"{d}/{name}.png"; specs.append(dict(name=p, **spec)); return p

    tt, tb = png("title_top", title_top()), png("title_bot", title_bot())
    subs = [(png(f"sub_{i}", subtitle_h(t)), a, b) for i, (a, b, t) in enumerate(SUBS)]
    json.dump(specs, open(f"{d}/spec.json", "w"), ensure_ascii=False)
    sh(["node", f"{HERE}/graphics.js", f"{d}/spec.json"])

    ins = ["-i", SRC, "-i", f"{OUT}/camel_farm.mp4"]
    fc = [f"[0:v]{GRADE},format=yuv420p,split=2[v0][bgsrc]"]
    # title plates on the vertical frame (they hide the purple plates burnt into the source)
    k = 2
    for p, y in ((tt, 368), (tb, 1277)):
        ins += ["-loop", "1", "-framerate", "30", "-t", f"{TITLE_END:.3f}", "-i", p]
        fc.append(f"[v{k - 2}][{k}:v]overlay=0:{y}:eof_action=pass:format=auto[v{k - 1}]")
        k += 1
    fc.append(f"[v{k - 2}]scale={FW}:{HH}:flags=lanczos,setsar=1[fg]")
    # background: same footage, filled, blurred, darkened (blur at low res for speed)
    fc.append("[bgsrc]scale=480:-2,crop=480:270,gblur=sigma=9,eq=brightness=-0.10:saturation=0.85,"
              f"scale={HW}:{HH}:flags=bicubic,setsar=1[bg]")
    fc.append(f"[bg][fg]overlay={FX}:0,"
              f"drawbox=x={FX - 3}:y=0:w=3:h={HH}:color=0xc9a24a@0.55:t=fill,"
              f"drawbox=x={FX + FW}:y=0:w=3:h={HH}:color=0xc9a24a@0.55:t=fill[c0]")
    last = "c0"
    for i, (p, a, b) in enumerate(subs):
        ins += ["-loop", "1", "-framerate", "30", "-t", f"{b - a:.3f}", "-i", p]
        fc.append(f"[{k}:v]format=rgba,fade=t=in:st=0:d=0.12:alpha=1,fade=t=out:st={b - a - 0.12:.3f}:d=0.12:alpha=1,"
                  f"setpts=PTS-STARTPTS+{a:.3f}/TB[s{i}]")
        fc.append(f"[{last}][s{i}]overlay=0:{HH - 240}:eof_action=pass:format=auto[c{i + 1}]")
        last = f"c{i + 1}"; k += 1
    fc.append(f"[{last}]format=yuv420p[vout]")
    open(f"{d}/filter.txt", "w").write(";\n".join(fc))
    out = f"{OUT}/camel_farm_1920x1080.mp4"
    sh(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex_script", f"{d}/filter.txt",
        "-map", "[vout]", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
        "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-c:a", "copy", "-movflags", "+faststart", "-shortest", out])
    print("->", out)


if __name__ == "__main__":
    main()
