#!/usr/bin/env python3
"""«Цены на бензин в Медине» — новый монтаж для @ravkhan_ksa (перезалив, не похожий на старый).

SRC=<исходник .mp4> STT=<stt.json scribe_v1> ISO=<голос без шума, audio-isolation> python3 build.py
В исходнике вшиты старые надписи: голубые цены и фиолетовые субтитры.
Они закрыты новыми плашками (карточка цен и подложка субтитров) в тех же местах.
"""
import json, os, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
SRC, ISO = os.environ["SRC"], os.environ["ISO"]
STT = json.load(open(os.environ["STT"]))
BUILD = pathlib.Path(os.environ.get("BUILD", HERE.parent / "build")); BUILD.mkdir(parents=True, exist_ok=True)
OUT = HERE.parent / "out"; OUT.mkdir(exist_ok=True)
FPS = 30
Z = 1.08  # постоянное лёгкое увеличение: другой кадр, края срезаны

GRADE = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,"
         "format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
         "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
         "eq=contrast=1.07:saturation=1.12:gamma=0.95,"
         "colorbalance=rs=0.03:bs=-0.03:rm=0.02:bm=-0.02,"
         "hqdn3d=1.5:1.5:3:3,unsharp=5:5:0.6:5:5:0.0,"
         f"crop={int(1080/Z)//2*2}:{int(1920/Z)//2*2},scale=1080:1920:flags=lanczos")

# (видео in/out, звук in) — звук берётся из того же места, кроме хука
SEG = [
    dict(v=(32.60, 34.70), a=11.85, hook=True),   # хук: крупный план стелы + «Цены на бензин в Медине»
    dict(v=(15.45, 23.30), tr="fade"),             # 95 / 91 / дизель
    dict(v=(24.55, 29.95), tr="fadewhite"),        # умножайте на 23–24
    dict(v=(34.55, 38.50), tr="fade"),             # дизель самый дешёвый
]
XF = 0.20
FIX = {"умно--": None, "средним": None, "1,77--": "1,77–", "79.": "1,79.", "23-24,": "23–24,",
       "Так,": None, "-": None}
RATE = 23

def run(c): subprocess.run(c, check=True)

def render(i, s):
    vin, vout = s["v"]; dur = vout - vin; ain = s.get("a", vin)
    out = BUILD / f"c{i:02d}.mov"
    if not (out.exists() and out.stat().st_size and not os.environ.get("FORCE")):
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{vin}", "-t", f"{dur}", "-i", SRC,
             "-ss", f"{ain}", "-t", f"{dur}", "-i", ISO, "-ss", f"{ain}", "-t", f"{dur}", "-i", SRC,
             "-filter_complex",
             f"[0:v]{GRADE},fps={FPS},setsar=1[v];"
             "[1:a]aresample=48000,aformat=channel_layouts=stereo[vo];"
             "[2:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=200,lowpass=f=5000,volume=0.06[amb];"
             "[vo][amb]amix=inputs=2:normalize=0[a]",
             "-map", "[v]", "-map", "[a]", "-c:v", "prores_ks", "-profile:v", "3", "-c:a", "pcm_s16le", str(out)])
    return out, dur

def T(t):
    t = max(t, 0); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"

def rrect(x1, y1, x2, y2, r):
    return (f"m {x1+r} {y1} l {x2-r} {y1} b {x2} {y1} {x2} {y1} {x2} {y1+r} l {x2} {y2-r} "
            f"b {x2} {y2} {x2} {y2} {x2-r} {y2} l {x1+r} {y2} b {x1} {y2} {x1} {y2} {x1} {y2-r} "
            f"l {x1} {y1+r} b {x1} {y1} {x1} {y1} {x1+r} {y1}")

def main():
    clips = [render(i, s) for i, s in enumerate(SEG)]
    starts, t = [], 0.0
    for i, (_, d) in enumerate(clips):
        if i: t -= XF
        starts.append(t); t += d
    total = t

    def m(src_t, i):  # время исходника → итоговая шкала для сегмента i
        s = SEG[i]; return starts[i] + src_t - s.get("a", s["v"][0])

    # слова → итоговая шкала
    words = []
    for i, s in enumerate(SEG):
        a0 = s.get("a", s["v"][0]); dur = s["v"][1] - s["v"][0]
        for w in STT["words"]:
            if w["type"] != "word" or not (a0 - 0.02 <= w["start"] and w["end"] <= a0 + dur + 0.02):
                continue
            txt = FIX.get(w["text"], w["text"]) if w["text"] in FIX else w["text"]
            if txt is None: continue
            words.append(dict(t=txt, s=m(w["start"], i), e=m(w["end"], i), seg=i))

    # куски по 3 слова / 16 знаков
    chunks, cur = [], []
    for w in words:
        if cur and (len(" ".join(x["t"] for x in cur + [w])) > 16 or len(cur) >= 3
                    or w["s"] - cur[-1]["e"] > 0.6 or w["seg"] != cur[-1]["seg"]):
            chunks.append(cur); cur = []
        cur.append(w)
        if w["t"].endswith((".", "!", "?")): chunks.append(cur); cur = []
    if cur: chunks.append(cur)

    GREEN, WHITE, YEL = "&H00A8F06C&", "&H00FFFFFF&", "&H004DD8FF&"
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Box,Arial,20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Sub,Inter Display Black,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,150,150,0,1
Style: Card,Inter Display Black,56,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,4,0,0,0,1
Style: CardS,Inter Display,30,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,4,0,0,0,1
Style: Hook,Inter Display Black,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,6,4,8,150,150,330,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    def box(t0, t1, x1, y1, x2, y2, r, col, alpha="&H10&", layer=0, extra=""):
        ev.append(f"Dialogue: {layer},{T(t0)},{T(t1)},Box,,0,0,0,,{{\\pos(0,0)\\p1\\1c{col}\\1a{alpha}\\bord0\\shad0{extra}}}{rrect(x1,y1,x2,y2,r)}{{\\p0}}")
    def txt(t0, t1, style, x, y, s, layer=2, extra=""):
        ev.append(f"Dialogue: {layer},{T(t0)},{T(t1)},{style},,0,0,0,,{{\\pos({x},{y}){extra}}}{s}")

    # 1) подложка субтитров — закрывает старые фиолетовые (≈242–832 × 1424–1532 после увеличения)
    box(0, total, 130, 1392, 950, 1566, 36, "&H1A1410&", "&H0A&")
    # 2) карточка цен — закрывает старые голубые (≈518–944 × 625–956)
    X1, Y1, X2, Y2 = 490, 596, 950, 990
    box(0, total, X1, Y1, X2, Y2, 34, "&H2A3A10&", "&H08&")          # тёмно-зелёная (BGR)
    box(0, total, X1, Y1, X2, Y1 + 70, 34, "&H3FB86C&", "&H00&", 1)  # шапка
    box(0, total, X1, Y1 + 40, X2, Y1 + 70, 0, "&H3FB86C&", "&H00&", 1)
    txt(0, total, "CardS", X1 + 28, Y1 + 36, "{\\b1\\c&H1A1410&}ЦЕНЫ · МЕДИНА · ARAMCO")

    rows = [("95", "2,33", 2.33, 16.26, 1), ("91", "2,18", 2.18, 18.70, 1), ("ДТ", "1,79", 1.79, 20.62, 1)]
    rub_t = m(27.04, 2)
    diesel_t = m(34.84, 3)
    for k, (lab, sar, val, t_src, seg) in enumerate(rows):
        y = Y1 + 130 + k * 95
        t_in = m(t_src, seg)
        txt(0, total, "Card", X1 + 28, y, f"{{\\c{YEL}}}{lab}")
        # до названной цены — «?», потом цена с «выпрыгиванием»
        txt(0, t_in, "Card", X1 + 140, y, "{\\alpha&H60&}?")
        txt(t_in, total, "Card", X1 + 140, y,
            f"{{\\fscx130\\fscy130\\t(0,160,\\fscx100\\fscy100)}}{sar}{{\\fs28\\c&HC8C8C8&}} SAR")
        rub = f"{val*RATE:.1f}".replace(".", ",")
        ev.append(f"Dialogue: 2,{T(rub_t + 0.15*k)},{T(total)},Card,,0,0,0,,"
                  f"{{\\an6\\pos({X2-26},{y})\\fs44\\c{GREEN}\\fad(150,0)}}≈{rub} ₽")
    # подсветка дизеля
    yd = Y1 + 130 + 2 * 95
    box(diesel_t, total, X1 + 10, yd - 44, X2 - 10, yd + 44, 22, "&H3FB86C&", "&HB0&", 1, "\\fad(200,0)")
    txt(diesel_t + 0.2, total, "CardS", X1 + 10, Y2 + 34, "{\\fs34\\b1\\c&HA8F06C&\\fad(200,0)}▲ ДИЗЕЛЬ — САМЫЙ ДЕШЁВЫЙ", layer=2)
    txt(rub_t, total, "CardS", X1 + 28, Y2 - 30, "{\\fs28\\c&HC8C8C8&\\fad(150,0)}в рублях, курс 23 ₽ за риал")

    # 3) хук на небе
    h1 = starts[1]
    ev.append(f"Dialogue: 3,{T(0)},{T(h1 + 0.1)},Hook,,0,0,0,,{{\\fad(0,150)\\fscx112\\fscy112\\t(0,180,\\fscx100\\fscy100)}}"
              f"СКОЛЬКО СТОИТ\\N{{\\c{YEL}}}БЕНЗИН\\N{{\\c&HFFFFFF&}}В САУДИИ?")
    # финал
    txt(total - 2.2, total, "Hook", 540, 330, "{\\an8\\fs56\\fad(200,0)}Сохрани — пригодится\\Nв поездке 🚗".replace(" 🚗", ""), layer=3)

    # 4) субтитры: текущее слово зелёное
    flat = [(c, k) for c in chunks for k in range(len(c))]
    spans = []
    for n, (c, k) in enumerate(flat):
        w = c[k]
        e = c[k+1]["s"] if k + 1 < len(c) else w["e"] + 0.3
        if n + 1 < len(flat): e = min(e, flat[n+1][0][flat[n+1][1]]["s"] - 0.01)
        e = max(e, w["s"] + 0.08)
        parts = [f"{{\\c{GREEN if j == k else WHITE}}}{x['t'].upper()}" for j, x in enumerate(c)]
        pop = "\\fscx106\\fscy106\\t(0,90,\\fscx100\\fscy100)" if k == 0 else ""
        ev.append(f"Dialogue: 2,{T(w['s'])},{T(e)},Sub,,0,0,0,,{{\\pos(540,1479){pop}}}" + " ".join(parts))
        spans.append((w["s"], e))
    # в паузах на подложке — тихая подпись, чтобы она не была пустой
    t0 = 0.0
    for a, b in spans + [(total, total)]:
        if a - t0 > 0.35:
            ev.append(f"Dialogue: 2,{T(t0)},{T(a)},Sub,,0,0,0,,{{\\pos(540,1479)\\fs40\\c&H9A9A9A&\\fad(120,120)}}МЕДИНА · ДЕКАБРЬ 2026")
        t0 = max(t0, b)

    (BUILD / "subs.ass").write_text(hdr + "\n".join(ev) + "\n", encoding="utf-8")

    inp = sum((["-i", str(p)] for p, _ in clips), [])
    fc = [f"[{i}:v]settb=1/{FPS}[n{i}]" for i in range(len(clips))]
    vl, al, acc = "[n0]", "[0:a]", clips[0][1]
    for i in range(1, len(clips)):
        fc.append(f"{vl}[n{i}]xfade=transition={SEG[i]['tr']}:duration={XF}:offset={acc-XF:.3f}[v{i}]")
        fc.append(f"{al}[{i}:a]acrossfade=d={XF}[a{i}]")
        vl, al = f"[v{i}]", f"[a{i}]"; acc += clips[i][1] - XF
    fc.append(f"{vl}ass={BUILD/'subs.ass'},format=yuv420p[vo]")
    fc.append(f"{al}afade=t=out:st={total-0.6:.2f}:d=0.6,loudnorm=I=-14:TP=-1.5:LRA=9[ao]")
    out = OUT / "fuel_v1.mp4"
    run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fc), "-map", "[vo]", "-map", "[ao]",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-r", str(FPS),
         "-maxrate", "16M", "-bufsize", "24M", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", str(out)])
    print(out, f"{total:.2f}s")

if __name__ == "__main__":
    main()
