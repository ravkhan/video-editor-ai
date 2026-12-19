# -*- coding: utf-8 -*-
"""Horizontal 1920x1080 version for YouTube: the vertical frame in the centre over a blurred copy of itself.

usage: SRC=/path/to/source.mp4 python3 horizontal.py   (after build.py; audio is taken from the vertical reel)
       env: SS/T to render only a piece (for previews), OUT_NAME, VERT (vertical reel with the final audio)
       -> ../out/camel_farm_1920x1080.mp4
Titles: the approved light "cinema" plates on the vertical frame. Subtitles: big, at the bottom of the
16:9 frame. RAVKHAN_KSA mark: bottom right of the 16:9 frame.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build
from build import (BUILD, OUT, PROJ, SRC, SUBS, GRADE, TITLE_END, HERE, BANDS, BAND_BLUR, BAND_WHITE,
                   LOGO_FILE, LOGO_ALPHA, sh, title_top_cinema, title_bot_cinema)

HW, HH = 1920, 1080
FW = 608                       # vertical frame scaled to 608x1080
FX = (HW - FW) // 2
LOGO_W, LOGO_M = 170, 40
VERT = os.environ.get("VERT", f"{OUT}/camel_farm_final.mp4")
SS = float(os.environ.get("SS", 0)); T = os.environ.get("T")


def subtitle_h(text):
    return dict(w=HW, h=180, html=f"""
<div style="width:{HW}px;height:180px;display:flex;justify-content:center;align-items:center">
 <div style="font-family:Lora;font-weight:600;color:#fffaf0;font-size:58px;line-height:1.2;text-align:center;
   text-shadow:0 2px 3px rgba(0,0,0,.9),0 0 20px rgba(0,0,0,.7),0 0 40px rgba(0,0,0,.5)">{text}</div>
</div>""")


def main():
    d = f"{BUILD}/h"; os.makedirs(d, exist_ok=True)
    specs = []

    def png(name, spec):
        p = f"{d}/{name}.png"; specs.append(dict(name=p, **spec)); return p

    tt, tb = png("title_top", title_top_cinema()), png("title_bot", title_bot_cinema())
    subs = [(png(f"sub_{i}", subtitle_h(t)), a, b) for i, (a, b, t) in enumerate(SUBS)]
    json.dump(specs, open(f"{d}/spec.json", "w"), ensure_ascii=False)
    sh(["node", f"{HERE}/graphics.js", f"{d}/spec.json"])

    cut = ["-ss", f"{SS}"] + (["-t", T] if T else [])
    ins = [*cut, "-i", SRC, *cut, "-i", VERT,
           "-loop", "1", "-framerate", "30", "-i", f"{PROJ}/assets/{LOGO_FILE}"]
    ts = f"+{SS:.3f}"   # overlays are timed on the full-video clock
    fc = [f"[0:v]setpts=PTS-STARTPTS{ts}/TB,{GRADE},format=yuv420p,split=2[v0][bgsrc]"]
    # light "cinema" bands + title text on the vertical frame (as in the vertical reel)
    fc.append(f"[v0]split={len(BANDS) + 1}[vm]" + "".join(f"[bs{i}]" for i in range(len(BANDS))))
    last = "vm"
    for i, (y, h) in enumerate(BANDS):
        k = f"{1 - BAND_WHITE:.3f}"; c = f"{254 * BAND_WHITE:.1f}"
        fc.append(f"[bs{i}]crop=1080:{h}:0:{y},gblur=sigma={BAND_BLUR},hue=s=0,format=rgb24,"
                  f"lutrgb=r='val*{k}+{c}':g='val*{k}+{c}':b='val*{k}+{c}',format=yuv420p[bd{i}]")
        fc.append(f"[{last}][bd{i}]overlay=0:{y}:enable='lt(t,{TITLE_END})'[vb{i}]"); last = f"vb{i}"
    n = 3
    for p, y in ((tt, BANDS[0][0]), (tb, BANDS[1][0])):
        ins += ["-loop", "1", "-framerate", "30", "-t", f"{TITLE_END:.3f}", "-i", p]
        fc.append(f"[{n}:v]setpts=PTS-STARTPTS[t{n}]")
        fc.append(f"[{last}][t{n}]overlay=0:{y}:eof_action=pass:format=auto[vt{n}]"); last = f"vt{n}"; n += 1
    fc.append(f"[{last}]scale={FW}:{HH}:flags=lanczos,setsar=1[fg]")
    # background: same footage, filled, blurred, darkened (blur at low res for speed)
    fc.append("[bgsrc]scale=480:-2,crop=480:270,gblur=sigma=9,eq=brightness=-0.10:saturation=0.85,"
              f"scale={HW}:{HH}:flags=bicubic,setsar=1[bg]")
    fc.append(f"[bg][fg]overlay={FX}:0,"
              f"drawbox=x={FX - 2}:y=0:w=2:h={HH}:color=white@0.35:t=fill,"
              f"drawbox=x={FX + FW}:y=0:w=2:h={HH}:color=white@0.35:t=fill[c0]")
    last = "c0"
    for i, (p, a, b) in enumerate(subs):
        ins += ["-loop", "1", "-framerate", "30", "-t", f"{b - a:.3f}", "-i", p]
        fc.append(f"[{n}:v]format=rgba,fade=t=in:st=0:d=0.12:alpha=1,fade=t=out:st={b - a - 0.12:.3f}:d=0.12:alpha=1,"
                  f"setpts=PTS-STARTPTS+{a:.3f}/TB[s{i}]")
        fc.append(f"[{last}][s{i}]overlay=0:{HH - 210}:eof_action=pass:format=auto[c{i + 1}]")
        last = f"c{i + 1}"; n += 1
    from PIL import Image
    w0, h0 = Image.open(f"{PROJ}/assets/{LOGO_FILE}").size
    lh = round(LOGO_W * h0 / w0 / 2) * 2
    fc.append(f"[2:v]scale={LOGO_W}:{lh}:flags=lanczos,format=rgba,colorchannelmixer=aa={LOGO_ALPHA}[lg]")
    fc.append(f"[{last}][lg]overlay=W-w-{LOGO_M}:H-h-{LOGO_M}:shortest=1:format=auto,"
              f"setpts=PTS-STARTPTS,format=yuv420p[vout]")
    open(f"{d}/filter.txt", "w").write(";\n".join(fc))
    out = f"{OUT}/" + os.environ.get("OUT_NAME", "camel_farm_1920x1080.mp4")
    sh(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex_script", f"{d}/filter.txt",
        "-map", "[vout]", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
        "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-c:a", "copy", "-movflags", "+faststart", "-shortest", out])
    print("->", out)


if __name__ == "__main__":
    main()
