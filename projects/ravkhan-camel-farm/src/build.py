# -*- coding: utf-8 -*-
"""Camel farm near Medina — reel for the personal page, full length, no cuts.

usage: SRC=/path/to/source.mp4 python3 build.py   -> ../out/camel_farm.mp4

Source: Google Drive 1vfvJyvGz4szORNXW4v6T0Z92RT6fuMgo (9416859A-….MP4, 1080x1920, 30 fps, 95.03 s).
The speech is mostly Avar; on request, subtitles only where Russian is spoken.
"""
import json, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
BUILD = os.path.join(PROJ, "build")
OUT = os.path.join(PROJ, "out")
SRC = os.environ["SRC"]
W, H = 1080, 1920

# the user's own title plates (burnt into the source, 0–3.5 s) redone in the brand style, same text
TITLE_END = 3.5
TITLE_TOP = ("Гъвараниязул ферма", "Мадинаялда")
TITLE_BOT = "РачIа Мадинаялда"

# Russian speech only (times from ElevenLabs scribe word timestamps, padded)
SUBS = [
    (48.60, 50.20, "За пределами Медины"),
    (54.75, 56.50, "Верблюжья ферма"),
    (72.50, 73.90, "Да, покажи"),
    (80.15, 81.70, "Чё скажешь?"),
    (83.10, 84.85, "Как вкус? Нормально?"),
    (84.90, 86.40, "Нравится?"),
    (86.45, 87.70, "Залетает?"),
    (87.75, 89.55, "Эспрессо лучше или молоко?"),
    (89.60, 90.42, "Эспрессо лучше,"),
    (90.42, 92.00, "но молоко полезнее"),
]

LOGO_FILE, LOGO_W, LOGO_ALPHA, LOGO_MARGIN = "logo_ravkhan_ksa_white.png", 150, 0.70, 44

GRADE = ("eq=contrast=1.05:saturation=1.03:gamma=0.98,"
         "colorbalance=rm=0.025:bm=-0.03:rh=0.02:bh=-0.025,vignette=angle=PI/5.5")


# title plate colours (bg top, bg bottom, border, outer ring, line 1, line 2)
PALETTES = {
    "green":  ("#125a43", "#0b3a2b", "#c9a24a", "rgba(201,162,74,.18)", "#f6efdf", "#e7cd8a"),
    "camel":  ("#4a3524", "#2e2016", "#d6ae74", "rgba(214,174,116,.20)", "#f6ead8", "#e6c48f"),
    "sand":   ("#efe3cc", "#dcc8a6", "#9c7a4e", "rgba(156,122,78,.22)", "#3b2a1b", "#7a5532"),
    "sunset": ("#9a5638", "#6e3a25", "#f2c39a", "rgba(242,195,154,.22)", "#fff3e6", "#ffd9b5"),
    "dusk":   ("#4a4150", "#2f2a35", "#e8b08a", "rgba(232,176,138,.22)", "#f7efe6", "#f0c3a3"),
}
PLATE = os.environ.get("PLATE", "cinema")


def sh(cmd):
    subprocess.run(cmd, check=True)


def subtitle(text):
    return dict(w=W, h=330, html=f"""
<div style="width:{W}px;height:330px;display:flex;justify-content:center;align-items:center;padding:0 70px">
 <div style="font-family:Lora;font-weight:600;color:#fffaf0;font-size:62px;line-height:1.22;text-align:center;
   text-shadow:0 2px 3px rgba(0,0,0,.85),0 0 22px rgba(0,0,0,.65),0 0 46px rgba(0,0,0,.45)">{text}</div>
</div>""")


def title_top(plate=None):
    a, b = TITLE_TOP
    g1, g2, bd, ring, t1, t2 = PALETTES[plate or PLATE]
    # opaque, so it fully hides the original purple plate (y 398–639, x 116–965)
    return dict(w=W, h=300, html=f"""
<div style="width:{W}px;height:300px;display:flex;justify-content:center;align-items:center">
 <div style="width:900px;height:276px;border-radius:30px;background:linear-gradient(180deg,{g1},{g2});
   border:3px solid {bd};box-shadow:0 0 0 8px {ring},0 10px 30px rgba(0,0,0,.45);
   display:flex;flex-direction:column;align-items:center;justify-content:center;position:relative">
  <div style="position:absolute;top:-17px;left:50%;width:30px;height:30px;margin-left:-15px;background:{g1};
    border:3px solid {bd};transform:rotate(45deg)"></div>
  <div style="font-family:Lora;font-weight:600;color:{t1};font-size:66px;line-height:1.15">{a}</div>
  <div style="display:flex;align-items:center;gap:14px;margin:12px 0 10px">
   <span style="width:120px;height:2px;background:linear-gradient(90deg,transparent,{bd})"></span>
   <span style="width:12px;height:12px;background:{bd};transform:rotate(45deg)"></span>
   <span style="width:120px;height:2px;background:linear-gradient(90deg,{bd},transparent)"></span>
  </div>
  <div style="font-family:Lora;font-weight:600;color:{t2};font-size:60px;letter-spacing:3px;line-height:1.1">{b}</div>
 </div></div>""")


def title_bot(plate=None):
    g1, g2, bd, ring, t1, t2 = PALETTES[plate or PLATE]
    # opaque, hides the original plate (y 1298–1455, x 118–963)
    return dict(w=W, h=200, html=f"""
<div style="width:{W}px;height:200px;display:flex;justify-content:center;align-items:center">
 <div style="width:900px;height:184px;border-radius:26px;background:linear-gradient(180deg,{g1},{g2});
   border:3px solid {bd};box-shadow:0 0 0 8px {ring},0 10px 30px rgba(0,0,0,.45);
   display:flex;align-items:center;justify-content:center">
  <div style="font-family:Lora;font-style:italic;color:{t2};font-size:64px">{TITLE_BOT}</div>
 </div></div>""")


# "cinema" title style (approved 2026-12-19): dark blurred, desaturated full-width band + thin white lines
BANDS = [(368, 300), (1277, 208)]          # (y, h) of the bands; they cover the purple plates in the source
# light version in the logo's colours (approved 2026-12-19, variant A): blurred grey video under 85% white,
# black letters and lines
BAND_WHITE, BAND_BLUR = 0.85, 30
INK, INK2 = "#111", "#333"
_LINE = f'<div style="width:860px;height:1.5px;background:{INK}"></div>'


def title_top_cinema():
    a, b = TITLE_TOP
    return dict(w=W, h=300, html=f"""<div style="width:{W}px;height:300px;display:flex;flex-direction:column;align-items:center;justify-content:center">
{_LINE}<div style="height:26px"></div>
<div style="font-family:Lora;font-weight:400;color:{INK};font-size:56px;letter-spacing:10px;text-transform:uppercase">{a}</div>
<div style="font-family:Lora;font-weight:400;color:{INK2};font-size:44px;letter-spacing:16px;text-transform:uppercase;margin-top:8px">{b}</div>
<div style="height:26px"></div>{_LINE}</div>""")


def title_bot_cinema():
    return dict(w=W, h=208, html=f"""<div style="width:{W}px;height:208px;display:flex;flex-direction:column;align-items:center;justify-content:center">
{_LINE}<div style="height:20px"></div>
<div style="font-family:Lora;font-style:italic;color:{INK};font-size:60px">{TITLE_BOT}</div>
<div style="height:20px"></div>{_LINE}</div>""")


def main():
    os.makedirs(BUILD, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    specs, ov = [], []

    def png(name, d):
        p = f"{BUILD}/{name}.png"; specs.append(dict(name=p, **d)); return p

    # (png, start, end, x, y, fade_in, fade_out)
    if PLATE == "cinema":
        ov.append((png("title_top", title_top_cinema()), 0.0, TITLE_END, 0, BANDS[0][0], 0.0, 0.0))
        ov.append((png("title_bot", title_bot_cinema()), 0.0, TITLE_END, 0, BANDS[1][0], 0.0, 0.0))
    elif PLATE != "none":   # "none": no title, the caller covers the burnt-in plates itself
        ov.append((png("title_top", title_top()), 0.0, TITLE_END, 0, 368, 0.0, 0.0))
        ov.append((png("title_bot", title_bot()), 0.0, TITLE_END, 0, 1277, 0.0, 0.0))
    for i, (a, b, t) in enumerate(SUBS):
        ov.append((png(f"sub_{i}", subtitle(t)), a, b, 0, 170, 0.12, 0.12))
    json.dump(specs, open(f"{BUILD}/spec.json", "w"), ensure_ascii=False)
    sh(["node", f"{HERE}/graphics.js", f"{BUILD}/spec.json"])

    # loudness: the phone audio is quiet (-23.7 LUFS) with sharp peaks -> gentle compression + limiter, ~-14 LUFS
    ln = ("acompressor=threshold=0.1:ratio=3:attack=10:release=200:makeup=2,volume=8dB,"
          "alimiter=limit=0.84:attack=3:release=80:level=false")

    ins = ["-i", SRC]
    fc = [f"[0:v]{GRADE},format=yuv420p[b0]"]
    last = "b0"
    if PLATE == "cinema":
        fc.append(f"[b0]split={len(BANDS) + 1}[bm]" + "".join(f"[bs{i}]" for i in range(len(BANDS))))
        last = "bm"
        for i, (y, h) in enumerate(BANDS):
            fc.append(f"[bs{i}]crop={W}:{h}:0:{y},gblur=sigma={BAND_BLUR},hue=s=0,format=rgb24,"
                      f"lutrgb=r='val*{1 - BAND_WHITE:.3f}+{254 * BAND_WHITE:.1f}':g='val*{1 - BAND_WHITE:.3f}+{254 * BAND_WHITE:.1f}':"
                      f"b='val*{1 - BAND_WHITE:.3f}+{254 * BAND_WHITE:.1f}',format=yuv420p[bd{i}]")
            fc.append(f"[{last}][bd{i}]overlay=0:{y}:enable='lt(t,{TITLE_END})'[bb{i}]")
            last = f"bb{i}"
    # small RAVKHAN_KSA mark, bottom right, whole video: the user's logo, white removed, white lines, 70%
    ins += ["-loop", "1", "-framerate", "30", "-i", f"{PROJ}/assets/{LOGO_FILE}"]
    from PIL import Image
    _w, _h = Image.open(f"{PROJ}/assets/{LOGO_FILE}").size
    lw = LOGO_W; lh = round(LOGO_W * _h / _w / 2) * 2
    fc.append(f"[1:v]scale={lw}:{lh}:flags=lanczos,format=rgba,colorchannelmixer=aa={os.environ.get('LOGO_ALPHA', LOGO_ALPHA)}[lg]")
    fc.append(f"[{last}][lg]overlay=W-w-{LOGO_MARGIN}:H-h-{LOGO_MARGIN}:shortest=1:format=auto[b1]")
    last = "b1"
    first_ov = 2
    for i, (p, a, b, x, y, fi, fo) in enumerate(ov):
        ins += ["-loop", "1", "-framerate", "30", "-t", f"{b - a:.3f}", "-i", p]
        f = "format=rgba"
        if fi:
            f += f",fade=t=in:st=0:d={fi}:alpha=1"
        if fo:
            f += f",fade=t=out:st={b - a - fo:.3f}:d={fo}:alpha=1"
        fc.append(f"[{i + first_ov}:v]{f},setpts=PTS-STARTPTS+{a:.3f}/TB[o{i}]")
        fc.append(f"[{last}][o{i}]overlay={x}:{y}:eof_action=pass:format=auto[m{i}]")
        last = f"m{i}"
    fc.append(f"[{last}]format=yuv420p[vout]")
    fc.append(f"[0:a]{ln},aresample=48000[aout]")
    open(f"{BUILD}/filter.txt", "w").write(";\n".join(fc))
    out = f"{OUT}/" + os.environ.get("OUT_NAME", "camel_farm.mp4")
    sh(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex_script", f"{BUILD}/filter.txt",
        "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
        "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "256k",
        "-movflags", "+faststart", "-shortest", out])
    print("->", out)


if __name__ == "__main__":
    main()
