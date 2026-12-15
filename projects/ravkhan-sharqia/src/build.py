#!/usr/bin/env python3
"""Перемонтаж ролика «Магазин Шаркия в Медине» для @ravkhan_ksa.

SRC=<путь к исходнику .mp4> STT=<stt.json от scribe_v1> python3 build.py
Результат: ../out/sharqia_v4.mp4
"""
import json, os, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
SRC = os.environ["SRC"]
STT = json.load(open(os.environ["STT"]))
BUILD = pathlib.Path(os.environ.get("BUILD", HERE.parent / "build"))
OUT = HERE.parent / "out"
BUILD.mkdir(parents=True, exist_ok=True); OUT.mkdir(exist_ok=True)
FPS = 30

# HLG (iPhone HDR) → SDR bt709 + мягкий грейд и резкость
GRADE = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,"
         "format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
         "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
         "eq=contrast=1.05:saturation=1.1:gamma=0.94,"
         "hqdn3d=1.5:1.5:3:3,unsharp=5:5:0.6:5:5:0.0")

# (видео in, out, punch-in зум, переход ПЕРЕД клипом, [звук in] если звук из другого места)
# текст субтитров: правки к распознаванию
SEG = [
    dict(img="cover", dur=2.90, a=0.95, tr=None, hook=True),  # хук = обложка с вывеской, плавный наезд
    dict(v=(3.95, 10.40),  zoom=1.00, tr="zoomin"),
    dict(v=(10.40, 15.10), zoom=1.12, tr="cut"),
    dict(v=(15.40, 23.40), zoom=1.00, tr="smoothup"),
    dict(v=(24.60, 31.00), zoom=1.08, tr="smoothleft", fix={"Лево": None, "направо": None, "здесь": None, "частный": None, "завод.": None}),
    dict(v=(31.00, 38.60), zoom=1.00, tr="cut"),
    dict(v=(43.80, 49.80), zoom=1.00, tr="fadewhite", fix={"Меняем": None}),
    dict(v=(49.80, 57.20), zoom=1.08, tr="cut"),
    dict(v=(57.20, 63.90), zoom=1.00, tr="zoomin", fix={"Вот.": None}),
    dict(v=(63.90, 66.00), zoom=1.08, tr="cut", fix={"Так,": None, "он": "он —", "Шаркия.": "Шаркия!"}),
    dict(v=(66.00, 71.00), zoom=1.00, tr="slideleft", broll=True),
    dict(v=(71.00, 76.20), zoom=1.08, tr="slideleft", broll=True),
    dict(v=(76.20, 78.60), zoom=1.00, tr="zoomin", fix={"вот": None}),
    dict(v=(78.60, 84.00), zoom=1.08, tr="slideup", broll=True),
    dict(v=(84.00, 90.00), zoom=1.00, tr="slideup", broll=True),
    dict(v=(90.00, 95.40), zoom=1.08, tr="slideup", broll=True),
    dict(v=(95.40, 100.15), zoom=1.00, tr="fade", end=True),
]
XF = 0.25   # длительность перехода

WORDS = [w for w in STT["words"] if w["type"] == "word"]

def run(cmd):
    subprocess.run(cmd, check=True)

COVER = os.environ.get("COVER", str(HERE.parent / "out" / "sharqia_cover.jpg"))

def render_cover_clip(i, s):
    dur = s["dur"]; n = int(round(dur * FPS))
    out = BUILD / f"c{i:02d}.mov"
    if out.exists() and out.stat().st_size > 0 and not os.environ.get("FORCE"):
        return out, dur
    # наезд 1.00→1.06 на 4× разрешении, чтобы движение было плавным (без ступенек)
    vf = (f"scale=4320:7680:flags=lanczos,zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':"
          f"y='ih*0.42-(ih*0.42/zoom)':d={n}:s=1080x1920:fps={FPS},setsar=1,format=yuv420p")
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{dur}", "-i", COVER,
         "-ss", f"{s['a']}", "-t", f"{dur}", "-i", SRC,
         "-map", "0:v", "-map", "1:a", "-vf", vf, "-frames:v", str(n),
         "-af", "aresample=48000,aformat=channel_layouts=stereo",
         "-c:v", "prores_ks", "-profile:v", "3", "-c:a", "pcm_s16le", "-shortest", str(out)])
    return out, dur

def render_clip(i, s):
    if "img" in s:
        return render_cover_clip(i, s)
    vin, vout = s["v"]; dur = vout - vin
    ain = s.get("a", vin)
    z = s["zoom"]
    vf = GRADE
    if z != 1.0:
        w, h = int(1080 / z) // 2 * 2, int(1920 / z) // 2 * 2
        vf += f",crop={w}:{h},scale=1080:1920:flags=lanczos"
    vf += f",fps={FPS},setsar=1"
    out = BUILD / f"c{i:02d}.mov"
    if out.exists() and out.stat().st_size > 0 and not os.environ.get("FORCE"):
        return out, dur
    run(["ffmpeg", "-v", "error", "-y",
         "-ss", f"{vin}", "-t", f"{dur}", "-i", SRC,
         "-ss", f"{ain}", "-t", f"{dur}", "-i", SRC,
         "-map", "0:v", "-map", "1:a", "-vf", vf,
         "-af", "aresample=48000,aformat=channel_layouts=stereo",
         "-c:v", "prores_ks", "-profile:v", "3", "-c:a", "pcm_s16le", str(out)])
    return out, dur

def captions_for(s, t0):
    """Слова из распознавания внутри звукового окна клипа → время на итоговой шкале."""
    if s.get("broll") or s.get("end"):
        return []
    vin, vout = s["v"]; ain = s.get("a", vin); dur = vout - vin
    fix = s.get("fix", {})
    out = []
    for w in WORDS:
        if w["start"] >= ain - 0.02 and w["end"] <= ain + dur + 0.02:
            txt = w["text"]
            if txt in fix:
                txt = fix[txt]
                if txt is None:
                    continue
            out.append(dict(t=txt, s=t0 + w["start"] - ain, e=t0 + w["end"] - ain))
    return out

def ass_time(t):
    t = max(t, 0); h = int(t // 3600); m = int(t % 3600 // 60); sec = t % 60
    return f"{h}:{m:02d}:{sec:05.2f}"

def chunk(words, maxc=16, maxw=3):
    ch, cur = [], []
    for w in words:
        if cur and (len(" ".join(x["t"] for x in cur + [w])) > maxc or len(cur) >= maxw
                    or w["s"] - cur[-1]["e"] > 0.6):
            ch.append(cur); cur = []
        cur.append(w)
        if w["t"].endswith((".", "!", "?")):
            ch.append(cur); cur = []
    if cur: ch.append(cur)
    return ch

def build_ass(caps, starts, total):
    Y = "&H004DD8FF&"   # жёлтый (BGR)
    W = "&H00FFFFFF&"
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display Black,72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,5,3,5,150,150,0,1
Style: Title,Inter Display Black,80,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,6,4,8,150,150,420,1
Style: Small,Inter Display,46,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,4,3,8,150,150,420,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    # каждое слово держится до следующего, без наложений
    flat = [(c, k) for c in caps for k in range(len(c))]
    ends = {}
    for n, (c, k) in enumerate(flat):
        w = c[k]
        e = c[k + 1]["s"] if k + 1 < len(c) else w["e"] + 0.25
        if n + 1 < len(flat):
            nc, nk = flat[n + 1]
            e = min(e, nc[nk]["s"] - 0.01)
        ends[id(w)] = max(e, w["s"] + 0.08)
    ev = []
    pos = "\\pos(540,1150)"
    for c in caps:
        for k, w in enumerate(c):
            st = w["s"]; en = ends[id(w)]
            parts = []
            for j, x in enumerate(c):
                col = Y if j == k else W
                parts.append(f"{{\\c{col}}}{x['t'].upper()}")
            pop = "\\fscx108\\fscy108\\t(0,90,\\fscx100\\fscy100)" if k == 0 else ""
            ev.append(f"Dialogue: 0,{ass_time(st)},{ass_time(en)},Cap,,0,0,0,,{{{pos}{pop}}}" + " ".join(parts))
    # крючок
    # финал
    e0 = starts[-1] + 0.2
    ev.append(f"Dialogue: 1,{ass_time(e0)},{ass_time(total)},Title,,0,0,0,,"
              f"{{\\fad(250,0)}}ШАРКИЯ\\N{{\\c{Y}\\fs64}}Медина · 2 этаж")
    ev.append(f"Dialogue: 1,{ass_time(e0 + 0.6)},{ass_time(total)},Small,,0,0,640,,{{\\fad(250,0)}}Сохрани, чтобы не потерять 📌".replace(" 📌", ""))
    return hdr + "\n".join(ev) + "\n"

def main():
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        clips = list(ex.map(lambda a: render_clip(*a), enumerate(SEG)))
    # шкала с учётом наложений переходов
    starts, t = [], 0.0
    for i, (_, d) in enumerate(clips):
        if i > 0 and SEG[i]["tr"] != "cut":
            t -= XF
        starts.append(t); t += d
    total = t
    caps = []
    for i, s in enumerate(SEG):
        if s.get("hook"):
            continue
        caps += chunk(captions_for(s, starts[i]))
    (BUILD / "subs.ass").write_text(build_ass(caps, starts, total), encoding="utf-8")

    inp = []
    for p, _ in clips:
        inp += ["-i", str(p)]
    fc = [f"[{i}:v]settb=1/{FPS}[n{i}]" for i in range(len(clips))]
    vlab, alab, acc = "[n0]", "[0:a]", clips[0][1]
    for i in range(1, len(clips)):
        tr = SEG[i]["tr"]
        if tr == "cut":
            fc.append(f"{vlab}{alab}[n{i}][{i}:a]concat=n=2:v=1:a=1[cv{i}][a{i}]")
            fc.append(f"[cv{i}]settb=1/{FPS}[v{i}]")
            acc += clips[i][1]
        else:
            off = acc - XF
            fc.append(f"{vlab}[n{i}]xfade=transition={tr}:duration={XF}:offset={off:.3f}[v{i}]")
            fc.append(f"{alab}[{i}:a]acrossfade=d={XF}:c1=tri:c2=tri[a{i}]")
            acc += clips[i][1] - XF
        vlab, alab = f"[v{i}]", f"[a{i}]"
    fc.append(f"{vlab}ass={BUILD/'subs.ass'},format=yuv420p[vo]")
    fc.append(f"{alab}highpass=f=80,afade=t=out:st={total-0.8:.2f}:d=0.8,"
              "loudnorm=I=-14:TP=-1.5:LRA=9[ao]")
    out = OUT / "sharqia_v4.mp4"
    run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fc),
         "-map", "[vo]", "-map", "[ao]",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-profile:v", "high",
         "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-colorspace", "bt709", "-r", str(FPS), "-g", "60", "-maxrate", "16M", "-bufsize", "24M",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)])
    print(out, f"{total:.2f}s")

if __name__ == "__main__":
    main()
