# -*- coding: utf-8 -*-
"""Build a report reel variant from the three Medina clips.

usage: python3 build.py proxies        # once: graded 1080x1920 proxies of the sources
       python3 build.py A [B V G]      # -> out/<variant>.mp4
"""
import json, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(__file__))
from scripts import VARIANTS, HADITH
import look

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
BUILD = os.path.join(PROJ, "build")
OUT = os.path.join(PROJ, "out")
SRC_DIR = os.environ.get("SRC_DIR", "/tmp/claude-0/s/233211074567/scratchpad/drive_in")
FPS = 30
XF = 0.45          # dissolve length
TEMPO = float(os.environ.get("TEMPO", 1.04))  # voice speed-up (1.0 = as generated)
TTSDIR = os.environ.get("TTSDIR", "tts")
AMB = os.environ.get("AMB", "1") == "1"   # clip ambience under the voice
AMB_LUFS = float(os.environ.get("AMB_LUFS", -34))
MUS_LUFS = float(os.environ.get("MUS_LUFS", -16))
NOMUS = os.environ.get("NOMUS", "0") == "1"   # deliver without nasheed

# Drive file ids -> what they show
SOURCES = {
    "shop":  ("1JH01N1a3NOlFFRNmjZXb8lZbfhjSmTyg", "eq=contrast=1.04:saturation=0.80:gamma=0.98,colorbalance=rm=0.03:gm=0.0:bm=-0.04"),  # IMG_6467
    "court": ("1MsJpIznmmr9_yfWqCYfYlfs-Lf4mmC7Y", "eq=contrast=1.06:saturation=1.04:brightness=0.015,colorbalance=rm=0.03:bm=-0.02:rh=0.02:bh=-0.03"),  # IMG_4472
    "masjid": ("1alHsTj4FWcTsxypfS_POMDF7pUK1-YlM", "eq=contrast=1.05:saturation=0.98:brightness=0.02,colorbalance=rm=0.02:bm=-0.03"),  # IMG_6560
}

# visual key -> list of (source, in, out) in source seconds
SHOTS = {
    "cover":  [("shop", 5.0, 9.6)],
    "stamp":  [("shop", 0.0, 4.8), ("shop", 9.5, 11.3)],
    "court":  [("court", 0.2, 3.2), ("court", 9.2, 13.2)],
    "inside": [("masjid", 0.0, 4.2)],
    "shelf":  [("masjid", 4.2, 8.7)],
    "hadith": [("court", 4.6, 9.0)],
    "dua":    [("court", 13.2, 16.6)],
}
# G has no shelf/court scene: its "inside" line covers carrying in + placing
SHOTS_G = dict(SHOTS, inside=[("court", 9.2, 12.0), ("masjid", 0.0, 4.2), ("masjid", 4.2, 7.0)])

PLATE = ("Коран-вакф за Габдельнура, сына Саляхетдина",
         "от дочери Эльмиры · Масджид ан-Набави · декабрь 2026")
END_DUA = ("تَقَبَّلَ اللَّهُ", "Да примет Аллах")


def sh(cmd):
    subprocess.run(cmd, check=True)


def dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", path]).decode())


def proxies():
    os.makedirs(f"{BUILD}/proxy", exist_ok=True)
    for key, (fid, grade) in SOURCES.items():
        src = f"{SRC_DIR}/{fid}.mov"
        sh(["ffmpeg", "-v", "error", "-y", "-i", src, "-an",
            "-vf", f"scale=1080:1920:flags=lanczos,fps={FPS},{grade},format=yuv420p",
            "-c:v", "libx264", "-preset", "medium", "-crf", "14", f"{BUILD}/proxy/{key}.mp4"])
        print("proxy", key)


def scene_clip(shots, length, out, hadith=False, zoom=0.045):
    key = json.dumps([shots, round(length, 3), hadith, zoom])
    if os.path.exists(out) and os.path.exists(out + ".key") and open(out + ".key").read() == key:
        avail = sum(b - a for _, a, b in shots)
        return min(1.0, max(0.42, avail / length))
    sp = _scene_clip(shots, length, out, hadith, zoom)
    open(out + ".key", "w").write(key)
    return sp


def _scene_clip(shots, length, out, hadith=False, zoom=0.045):
    avail = sum(b - a for _, a, b in shots)
    speed = min(1.0, max(0.42, avail / length))
    ins, parts = [], []
    for i, (src, a, b) in enumerate(shots):
        ins += ["-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", f"{BUILD}/proxy/{src}.mp4"]
        parts.append(f"[{i}:v]setpts=PTS-STARTPTS,fps={FPS}[p{i}]")
    n = len(shots)
    chain = ";".join(parts) + ";" + "".join(f"[p{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[c];"
    chain += f"[c]setpts=PTS/{speed:.4f},fps={FPS},trim=duration={length:.3f},setpts=PTS-STARTPTS,"
    # gentle push-in
    chain += (f"scale=w='2*trunc(540*(1+{zoom}*t/{length:.3f}))':h=-2:eval=frame:flags=bicubic,"
              f"crop=1080:1920,setsar=1")
    if hadith:
        chain += ",gblur=sigma=10,eq=brightness=-0.10:saturation=0.85"
    chain += ",tpad=stop_mode=clone:stop_duration=2,trim=duration=" + f"{length:.3f}" + ",format=yuv420p[v]"
    sh(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", chain, "-map", "[v]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-r", str(FPS), out])
    return speed


def words_of(s):
    s = s.replace("́", "")
    return re.findall(r"[\wёЁ\-]+|ﷺ", s)


def chunk_subs(sub_text, chars, t_offset):
    """Split the on-screen line into chunks, timed by the TTS character alignment."""
    # TTS words with times
    tw, cur, t0 = [], "", None
    for ch, a, b in chars:
        if ch == "́":
            continue
        if re.match(r"[\wёЁ\-]", ch):
            if not cur:
                t0 = a
            cur += ch; t1 = b
        elif cur:
            tw.append((cur.lower(), t0, t1)); cur = ""
    if cur:
        tw.append((cur.lower(), t0, t1))
    # on-screen tokens (keep punctuation attached)
    toks = sub_text.split()
    timed, k = [], 0
    for tok in toks:
        core = words_of(tok)
        need = 3 if "ﷺ" in tok else max(1, len([w for w in core if w != "ﷺ"]))
        if k >= len(tw):
            timed.append((tok, timed[-1][1], timed[-1][2])); continue
        a = tw[k][1]; k2 = min(len(tw), k + need); b = tw[k2 - 1][2]; k = k2
        timed.append((tok, a, b))
    # group into chunks of <= 34 chars, prefer breaking after punctuation
    chunks, cur = [], []
    for i, (tok, a, b) in enumerate(timed):
        cur.append((tok, a, b))
        text = " ".join(t for t, _, _ in cur)
        nxt = timed[i + 1][0] if i + 1 < len(timed) else ""
        if (len(text) + 1 + len(nxt) > 34) or (re.search(r"[.,:;?!»]$", tok) and len(text) >= 12) or not nxt:
            chunks.append([text, cur[0][1] + t_offset, cur[-1][2] + t_offset]); cur = []
    # glue "ﷺ." chunk orphan back
    out = []
    for c in chunks:
        if out and len(c[0]) <= 3:
            out[-1][0] += " " + c[0]; out[-1][2] = c[2]
        else:
            out.append(c)
    # each chunk shows until the next starts
    for i in range(len(out) - 1):
        out[i][2] = max(out[i][2], out[i + 1][1] - 0.05)
    return out


def build(v):
    cfg = VARIANTS[v]
    shots = SHOTS_G if v == "G" else SHOTS
    vd = f"{BUILD}/{v}"; os.makedirs(vd, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    lines = {L["sid"]: L for L in json.load(open(f"{BUILD}/{TTSDIR}/{v}/lines.json"))}
    # voice files sped up to the natural pace
    for sid, L in lines.items():
        sh(["ffmpeg", "-v", "error", "-y", "-i", f"{BUILD}/{TTSDIR}/{v}/{L['file']}",
            "-af", f"atempo={TEMPO}", f"{vd}/voice_{sid}.wav"])
        L["d"] = dur(f"{vd}/voice_{sid}.wav")

    # --- timeline
    scenes, T = [], 0.0
    for idx, (sid, _tts, sub) in enumerate(cfg["scenes"]):
        L = lines.get(sid)
        lead = 0.55 if idx == 0 else 0.4
        if sid == "hadith":
            lead = 0.7
            D = lead + L["d"] + 1.2
        elif L:
            D = lead + L["d"] + 0.35
        else:
            D, lead = 3.0, 0
        scenes.append(dict(sid=sid, T=T, D=D, lead=lead, line=L, sub=sub))
        T += D
    end_T, end_D = T, 4.2
    total = end_T + end_D

    # --- visuals
    clips = []
    for k, s in enumerate(scenes):
        out = f"{vd}/scene_{k}_{s['sid']}.mp4"
        sp = scene_clip(shots[s["sid"]], s["D"] + XF, out, hadith=(s["sid"] == "hadith"))
        clips.append(out)
        print(v, s["sid"], f"T={s['T']:.2f} D={s['D']:.2f} speed={sp:.2f}")

    # --- overlays
    specs, ov = [], []
    def png(name, d):
        p = f"{vd}/{name}.png"; specs.append(dict(name=p, **d)); return p
    badge = png("badge", look.badge())
    plate = png("plate", look.plate(*PLATE))
    endc = png("end", look.end_card(*END_DUA))
    hd = HADITH[cfg["hadith"]]
    hcard = png("hadith", look.hadith_card(hd["ar"], hd["ru"], hd["src"]))
    for k, s in enumerate(scenes):
        if s["sid"] == "hadith":
            ov.append((hcard, s["T"] + 0.35, s["T"] + s["D"] + 0.1, 0, 0, 0.45))
        elif s["line"]:
            t_line = s["T"] + s["lead"]
            chs = [(c, a / TEMPO, b / TEMPO) for c, a, b in s["line"]["chars"]]
            cs = chunk_subs(s["sub"], chs, t_line)
            for j, (text, a, b) in enumerate(cs):
                p = png(f"sub_{k}_{j}", look.subtitle(text))
                start = a - 0.08 if j == 0 else a - 0.04
                end = (cs[j + 1][1] - 0.06) if j + 1 < len(cs) else min(b + 0.35, s["T"] + s["D"] + 0.2)
                ov.append((p, start, end, 0, 190, 0.1))
    first_plate = next(s["T"] for s in scenes if s["sid"] == "stamp") + 0.3
    ov.append((plate, first_plate, end_T + 0.1, 0, 1365, 0.5))
    ov.append((badge, 0.0, end_T + 0.2, (1080 - 210) // 2, 1525, 0.4))
    ov.append((endc, end_T, total + 1, 0, 0, XF))
    json.dump(specs, open(f"{vd}/spec.json", "w"), ensure_ascii=False)
    sh(["node", f"{HERE}/graphics.js", f"{vd}/spec.json"])

    # --- base video: dissolves between scenes
    ins, fc, last = [], [], "0:v"
    for c in clips:
        ins += ["-i", c]
    for k in range(1, len(clips)):
        o = f"x{k}"
        fc.append(f"[{last}][{k}:v]xfade=transition=fade:duration={XF}:offset={scenes[k]['T']:.3f}[{o}]")
        last = o
    n = len(clips)
    fc.append(f"[{last}]tpad=stop_mode=clone:stop_duration={end_D + 1}[base]"); last = "base"
    # overlays
    for i, (p, a, b, x, y, fd) in enumerate(ov):
        d = max(0.3, b - a)
        ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d:.3f}", "-i", p]
        fc.append(f"[{n + i}:v]format=rgba,fade=t=in:st=0:d={fd}:alpha=1,"
                  f"fade=t=out:st={max(0, d - fd):.3f}:d={fd}:alpha=1,setpts=PTS-STARTPTS+{a:.3f}/TB[o{i}]")
        fc.append(f"[{last}][o{i}]overlay={x}:{y}:eof_action=pass:format=auto[m{i}]")
        last = f"m{i}"
    fc.append(f"[{last}]trim=duration={total:.3f},format=yuv420p[vout]")

    # --- location ambience from the clips themselves (makes the voice feel recorded on site)
    amb = f"{vd}/ambience.wav"
    if AMB:
        pieces = []
        for k, sc in enumerate(scenes):
            src, a, _ = shots[sc["sid"]][0]
            pk = f"{vd}/amb_{k}.wav"
            sh(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-ss", f"{a:.3f}",
                "-i", f"{SRC_DIR}/{SOURCES[src][0]}.mov", "-map", "0:a:0", "-t", f"{sc['D'] + XF:.3f}",
                "-ac", "2", "-ar", "48000", pk])
            pieces.append(pk)
        ai = sum((["-i", p_] for p_ in pieces), [])
        chain, last_a = [], "0:a"
        for k in range(1, len(pieces)):
            chain.append(f"[{last_a}][{k}:a]acrossfade=d={XF}:c1=tri:c2=tri[c{k}]"); last_a = f"c{k}"
        chain.append(f"[{last_a}]highpass=f=90,lowpass=f=9000,apad,atrim=duration={total:.3f},"
                     f"afade=t=out:st={end_T:.3f}:d=1.5[amb]")
        sh(["ffmpeg", "-v", "error", "-y", *ai, "-filter_complex", ";".join(chain), "-map", "[amb]", amb])

    # --- audio: voice bus + nasheed with gentle sidechain
    a_in = n + len(ov)
    voice_ins, vparts = [], []
    j = 0
    for s in scenes:
        if s["line"]:
            voice_ins += ["-i", f"{vd}/voice_{s['sid']}.wav"]
            ms = int(round((s["T"] + s["lead"]) * 1000))
            vparts.append(f"[{a_in + j}:a]aresample=48000,adelay={ms}|{ms}[v{j}]")
            j += 1
    ins += voice_ins
    ins += ["-i", f"{BUILD}/music/nasheed_75s.mp3"]
    mus = a_in + j
    fc += vparts
    fc.append("".join(f"[v{i}]" for i in range(j)) +
              f"amix=inputs={j}:normalize=0,apad,atrim=duration={total:.3f},"
              f"loudnorm=I=-15:TP=-2:LRA=9,aresample=48000,asplit=2[vo][vsc]")
    if NOMUS:
        # no nasheed: the user adds their own
        fc.append(f"[{mus}:a]anullsink")
        fc.append("[vsc]anullsink")
        fc.append("[vo]asplit=2[vo][vstem]")
        fc.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={total:.3f}[mstem]")
        mixin = ["[vo]"]
    else:
        fc.append(f"[{mus}:a]aresample=48000,atrim=duration={total:.3f},highpass=f=130,"
                  f"equalizer=f=900:t=q:w=1:g=5,equalizer=f=1800:t=q:w=1:g=2,loudnorm=I={MUS_LUFS}:TP=-3,aresample=48000,"
                  f"afade=t=in:d=1.2,afade=t=out:st={total - 2.6:.3f}:d=2.6[mu]")
        fc.append("[mu][vsc]sidechaincompress=threshold=0.06:ratio=2:attack=20:release=400,asplit=2[duck][mstem]")
        fc.append("[vo]asplit=2[vo][vstem]")
        mixin = ["[vo]", "[duck]"]
    if AMB:
        ins += ["-i", amb]
        fc.append(f"[{mus + 1}:a]loudnorm=I={AMB_LUFS}:TP=-9,aresample=48000[ambn]")
        mixin.append("[ambn]")
    fc.append("".join(mixin) + f"amix=inputs={len(mixin)}:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]")

    script = f"{vd}/filter.txt"
    open(script, "w").write(";\n".join(fc))
    out = f"{OUT}/{v}.mp4"
    sh(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex_script", script,
        "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
        "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "256k",
        "-movflags", "+faststart", "-t", f"{total:.3f}", out,
        "-map", "[vstem]", f"{vd}/stem_voice.wav", "-map", "[mstem]", f"{vd}/stem_music.wav"])
    json.dump(dict(scenes=[{k: s[k] for k in ("sid", "T", "D", "lead")} for s in scenes], total=total),
              open(f"{vd}/timeline.json", "w"), indent=1)
    print(v, "->", out, f"{total:.1f}s")


if __name__ == "__main__":
    for a in sys.argv[1:]:
        proxies() if a == "proxies" else build(a)
