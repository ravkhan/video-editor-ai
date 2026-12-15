# -*- coding: utf-8 -*-
"""Water and dates reel, variant 1: voice, edit, subtitles, hadith card, logo.

usage: python3 reel.py tts     # voice the lines (user's clone, calm settings)
       python3 reel.py build   # -> out/reel_v1.mp4 (no nasheed)
Reuses the graphics and helpers of projects/elmira-waqf.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
ELMIRA = os.path.join(PROJ, "..", "elmira-waqf", "src")
sys.path.insert(0, ELMIRA)
os.environ.setdefault("STAB", "0.6")
os.environ.setdefault("SPEED", "0.95")
import tts as T          # noqa: E402  (ElevenLabs call with the user's voice)
import look              # noqa: E402
from build import chunk_subs, sh, dur  # noqa: E402
sys.path.insert(0, HERE)
from shots import SHOTS, src_path  # noqa: E402

BUILD = os.path.join(PROJ, "build"); OUT = os.path.join(PROJ, "out")
FPS, XF = 30, 0.45
S = "́"
SAL = "саллаллаху алейхи вассалям"

HADITH = dict(ar="أَفْضَلُ الصَّدَقَةِ سَقْيُ الْمَاءِ",
              ru="«Лучшая садака — напоить водой»",
              src="Абу Дауд, 1679")

# scene: (id, shots, target length s, tts text, on-screen text)
SCENES = [
    ("place", ["s01_place", "s02_pack", "s03_bottle"], 5.8,
     f"Ночь в Меди{S}не. Мы оставляем во{S}ду на пути к Мечети Пророка {SAL}.",
     "Ночь в Медине. Мы оставляем воду на пути к Мечети Пророка ﷺ."),
    ("take", ["s04_take", "s05_boy", "s05b_carry"], 7.6,
     "Кто-то берёт на ходу, кто-то для своих детей.",
     "Кто-то берёт на ходу, кто-то для своих детей."),
    ("dates", ["s06_tray", "s07_give", "s08_hands"], 10.0,
     f"А рядом фи{S}ники. Из рук в руки, паломникам со всего мира.",
     "А рядом финики. Из рук в руки, паломникам со всего мира."),
    ("hadith", ["s13_crowd"], None,
     f"Проро{S}к {SAL} сказал: лучшая са{S}дака{S}, это напои{S}ть водо{S}й.",
     None),
    ("dua", ["s10_walk", "s12_left"], None,
     f"Да примет Аллах вашу са{S}даку{S}.",
     "Да примет Аллах вашу садаку."),
]
SHOT = {n: (src, a, b) for n, src, a, b in SHOTS}
TD = os.path.join(BUILD, "tts")


def do_tts():
    os.makedirs(TD, exist_ok=True)
    items = [(sid, t) for sid, _, _, t, _ in SCENES]
    audio, al = T.call(" ".join(t for _, t in items))
    open(f"{TD}/full.mp3", "wb").write(audio)
    st, en = al["character_start_times_seconds"], al["character_end_times_seconds"]
    lines, pos = [], 0
    for sid, t in items:
        a, b = pos, pos + len(t) - 1
        lines.append(dict(sid=sid, text=t, a=a, b=b, t0=st[a], t1=en[b])); pos += len(t) + 1
    total = en[-1] + 0.3
    for i, L in enumerate(lines):
        c0 = 0.0 if i == 0 else max(L["t0"] - 0.12, (lines[i - 1]["t1"] + L["t0"]) / 2)
        c1 = total if i == len(lines) - 1 else min(L["t1"] + 0.25, (L["t1"] + lines[i + 1]["t0"]) / 2)
        T.to_wav(f"{TD}/full.mp3", f"{TD}/{L['sid']}.wav", c0, c1)
        L.update(dur=c1 - c0, chars=[(al["characters"][k], st[k] - c0, en[k] - c0) for k in range(L["a"], L["b"] + 1)])
        print(L["sid"], f"{L['dur']:.2f}s")
    json.dump(lines, open(f"{TD}/lines.json", "w"), ensure_ascii=False, indent=1)


def scene_clip(shots, length, out, hadith=False, zoom=0.04):
    """Concatenate the blurred shot renders at real speed (no slow motion: it duplicates frames and
    stutters), trimmed to `length`, with a smooth sub-pixel push-in (perspective, bicubic)."""
    durs = [dur(f"{BUILD}/shots/{s}.mp4") for s in shots]
    avail = sum(durs)
    if avail < length:
        print(f"  WARNING: {shots} have {avail:.2f}s for {length:.2f}s, last frame is held")
    ins, parts = [], []
    for i, (s, d) in enumerate(zip(shots, durs)):
        take = min(d, d / avail * length + 0.05) if avail > length else d
        start = (d - take) / 2 if len(shots) > 1 else 0.0
        ins += ["-ss", f"{start:.3f}", "-t", f"{take:.3f}", "-i", f"{BUILD}/shots/{s}.mp4"]
        parts.append(f"[{i}:v]setpts=PTS-STARTPTS,fps={FPS}[p{i}]")
    n = len(shots)
    c = f"({zoom / 2:.4f}*min(1,in/{length * FPS:.1f}))"   # margin cropped on each side, grows to zoom/2
    persp = (f"perspective=x0='W*{c}':y0='H*{c}':x1='W*(1-{c})':y1='H*{c}':"
             f"x2='W*{c}':y2='H*(1-{c})':x3='W*(1-{c})':y3='H*(1-{c})':interpolation=cubic:eval=frame")
    fc = ";".join(parts) + ";" + "".join(f"[p{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[c];"
    fc += f"[c]tpad=stop_mode=clone:stop_duration=3,trim=duration={length:.3f},setpts=PTS-STARTPTS,{persp},setsar=1"
    if hadith:
        fc += ",gblur=sigma=22,eq=brightness=-0.12:saturation=0.8"
    fc += ",format=yuv420p[v]"
    sh(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[v]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-r", str(FPS), out])
    return min(1.0, avail / length)


def ambience(shots, length, out):
    """Location sound from the first source clip of the scene (no slow-down)."""
    src, a, _ = SHOT[shots[0]]
    sh(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-ss", f"{a:.3f}", "-i", src_path(src),
        "-map", "0:a:0", "-t", f"{length:.3f}", "-ac", "2", "-ar", "48000", out])


def build():
    vd = f"{BUILD}/v1"; os.makedirs(vd, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    lines = {L["sid"]: L for L in json.load(open(f"{TD}/lines.json"))}
    scenes, t = [], 0.0
    for i, (sid, shots, target, _, sub) in enumerate(SCENES):
        L = lines[sid]; L["d"] = dur(f"{TD}/{sid}.wav")
        lead = 0.6 if i == 0 else (0.7 if sid == "hadith" else 0.4)
        need = lead + L["d"] + (1.4 if sid == "hadith" else 0.5)
        D = max(target or 0, need)
        scenes.append(dict(sid=sid, shots=shots, T=t, D=D, lead=lead, line=L, sub=sub)); t += D
    end_T, end_D = t, 3.5
    total = end_T + end_D

    clips = []
    for k, s in enumerate(scenes):
        out = f"{vd}/scene_{k}.mp4"
        sp = scene_clip(s["shots"], s["D"] + XF, out, hadith=s["sid"] == "hadith")
        ambience(s["shots"], s["D"] + XF, f"{vd}/amb_{k}.wav")
        clips.append(out); print(s["sid"], f"T={s['T']:.2f} D={s['D']:.2f} speed={sp:.2f}")

    specs, ov = [], []
    def png(name, d):
        p = f"{vd}/{name}.png"; specs.append(dict(name=p, **d)); return p
    badge = png("badge", look.badge())
    endc = png("end", look.end_card())
    hcard = png("hadith", look.hadith_card(HADITH["ar"], HADITH["ru"], HADITH["src"]))
    for k, s in enumerate(scenes):
        if s["sid"] == "hadith":
            ov.append((hcard, s["T"] + 0.35, s["T"] + s["D"] + 0.1, 0, 0, 0.45)); continue
        t_line = s["T"] + s["lead"]
        cs = chunk_subs(s["sub"], s["line"]["chars"], t_line)
        for j, (text, a, b) in enumerate(cs):
            p = png(f"sub_{k}_{j}", look.subtitle(text))
            end = (cs[j + 1][1] - 0.06) if j + 1 < len(cs) else min(b + 0.35, s["T"] + s["D"] + 0.2)
            ov.append((p, a - (0.08 if j == 0 else 0.04), end, 0, 190, 0.1))
    ov.append((badge, 0.0, end_T + 0.2, (1080 - 210) // 2, 1525, 0.4))
    ov.append((endc, end_T, total + 1, 0, 0, XF))
    json.dump(specs, open(f"{vd}/spec.json", "w"), ensure_ascii=False)
    sh(["node", os.path.join(ELMIRA, "graphics.js"), f"{vd}/spec.json"])

    ins, fc, last = [], [], "0:v"
    for c in clips:
        ins += ["-i", c]
    for k in range(1, len(clips)):
        fc.append(f"[{last}][{k}:v]xfade=transition=fade:duration={XF}:offset={scenes[k]['T']:.3f}[x{k}]"); last = f"x{k}"
    n = len(clips)
    fc.append(f"[{last}]tpad=stop_mode=clone:stop_duration={end_D + 1}[base]"); last = "base"
    for i, (p, a, b, x, y, fd) in enumerate(ov):
        d = max(0.3, b - a)
        ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d:.3f}", "-i", p]
        fc.append(f"[{n + i}:v]format=rgba,fade=t=in:st=0:d={fd}:alpha=1,fade=t=out:st={max(0, d - fd):.3f}:d={fd}:alpha=1,"
                  f"setpts=PTS-STARTPTS+{a:.3f}/TB[o{i}]")
        fc.append(f"[{last}][o{i}]overlay={x}:{y}:eof_action=pass:format=auto[m{i}]"); last = f"m{i}"
    fc.append(f"[{last}]trim=duration={total:.3f},format=yuv420p[vout]")

    a0 = n + len(ov); j = 0; vp = []
    for s in scenes:
        ins += ["-i", f"{TD}/{s['sid']}.wav"]; ms = int(round((s["T"] + s["lead"]) * 1000))
        vp.append(f"[{a0 + j}:a]aresample=48000,adelay={ms}|{ms}[v{j}]"); j += 1
    fc += vp
    fc.append("".join(f"[v{i}]" for i in range(j)) + f"amix=inputs={j}:normalize=0,apad,atrim=duration={total:.3f},"
              "loudnorm=I=-15:TP=-2:LRA=9,aresample=48000[vo]")
    ai = a0 + j
    for k in range(n):
        ins += ["-i", f"{vd}/amb_{k}.wav"]
    chain, la = [], f"{ai}:a"
    for k in range(1, n):
        chain.append(f"[{la}][{ai + k}:a]acrossfade=d={XF}:c1=tri:c2=tri[ac{k}]"); la = f"ac{k}"
    fc += chain
    fc.append(f"[{la}]highpass=f=90,lowpass=f=9000,apad,atrim=duration={total:.3f},loudnorm=I=-34:TP=-9,"
              f"afade=t=out:st={end_T:.3f}:d=1.5,aresample=48000[amb]")
    fc.append("[vo][amb]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]")
    open(f"{vd}/filter.txt", "w").write(";\n".join(fc))
    out = f"{OUT}/reel_v1.mp4"
    sh(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex_script", f"{vd}/filter.txt",
        "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
        "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
        "-t", f"{total:.3f}", out])
    fix_loudness(out)
    print("->", out, f"{total:.1f}s")


def fix_loudness(path, target=-14.0):
    """Second pass: measure integrated loudness and correct the gain (one-pass loudnorm undershoots)."""
    import re as _re
    r = subprocess.run(["ffmpeg", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    I = float(_re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    g = target - I
    if abs(g) < 0.3:
        return
    tmp = path + ".tmp.mp4"
    sh(["ffmpeg", "-v", "error", "-y", "-i", path, "-map", "0:v", "-map", "0:a", "-c:v", "copy",
        "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:level=false", "-c:a", "aac", "-b:a", "256k",
        "-movflags", "+faststart", tmp])
    os.replace(tmp, path)
    print(f"loudness {I:.1f} -> gain {g:+.1f} dB")


if __name__ == "__main__":
    {"tts": do_tts, "build": build}[sys.argv[1]]()
