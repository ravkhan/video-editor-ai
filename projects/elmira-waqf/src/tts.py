# -*- coding: utf-8 -*-
"""Voice each variant in one ElevenLabs request, then cut it into scene lines.

usage: python3 tts.py A [B V G]   -> build/tts/<V>/scene_<i>.wav + lines.json
Single-scene regeneration: python3 tts.py A --scene 2 [--speed 1.08]
"""
import base64, json, os, subprocess, sys
import requests

sys.path.insert(0, os.path.dirname(__file__))
from scripts import VARIANTS, HADITH

VOICE = "sgwHGyYGkhvF8IVzPnUA"  # "Ravkhan - Ваша садака" (user's own clone)
MODEL = "eleven_multilingual_v2"
SETTINGS = dict(stability=float(os.environ.get("STAB", 0.5)), similarity_boost=1.0, style=0.0, use_speaker_boost=True,
                speed=float(os.environ.get("SPEED", 1.0)))
ROOT = os.path.join(os.path.dirname(__file__), "..", "build", os.environ.get("TTSDIR", "tts"))


def scene_texts(v):
    out = []
    for sid, tts, sub in VARIANTS[v]["scenes"]:
        if sid == "hadith":
            out.append((sid, HADITH[VARIANTS[v]["hadith"]]["tts"]))
        elif tts:
            out.append((sid, tts))
    return out


def call(text, prev=None, nxt=None, speed=None):
    body = dict(text=text, model_id=MODEL, voice_settings=dict(SETTINGS, speed=speed or SETTINGS["speed"]))
    if prev: body["previous_text"] = prev
    if nxt: body["next_text"] = nxt
    r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps",
                      params=dict(output_format="mp3_44100_128"),
                      headers={"xi-api-key": "x", "Content-Type": "application/json"},
                      json=body, timeout=300)
    r.raise_for_status()
    d = r.json()
    return base64.b64decode(d["audio_base64"]), d["alignment"]


def to_wav(mp3, wav, start=None, end=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", mp3]
    if start is not None:
        cmd += ["-ss", f"{start:.3f}", "-to", f"{end:.3f}"]
    cmd += ["-ar", "48000", "-ac", "1", wav]
    subprocess.run(cmd, check=True)


def full(v):
    d = os.path.join(ROOT, v); os.makedirs(d, exist_ok=True)
    items = scene_texts(v)
    text = " ".join(t for _, t in items)
    audio, al = call(text)
    open(f"{d}/full.mp3", "wb").write(audio)
    json.dump(al, open(f"{d}/full_alignment.json", "w"), ensure_ascii=False)
    starts, ends = al["character_start_times_seconds"], al["character_end_times_seconds"]
    # character index ranges of each scene text
    lines, pos = [], 0
    for sid, t in items:
        a, b = pos, pos + len(t) - 1
        lines.append(dict(sid=sid, text=t, a=a, b=b, t0=starts[a], t1=ends[b]))
        pos += len(t) + 1
    total = ends[-1] + 0.3
    for i, L in enumerate(lines):
        # cut halfway into the silence around the line, but keep a short tail/head
        cut0 = 0.0 if i == 0 else max(L["t0"] - 0.12, (lines[i - 1]["t1"] + L["t0"]) / 2)
        cut1 = total if i == len(lines) - 1 else min(L["t1"] + 0.25, (L["t1"] + lines[i + 1]["t0"]) / 2)
        L["cut0"], L["cut1"] = cut0, cut1
        to_wav(f"{d}/full.mp3", f"{d}/scene_{i}.wav", cut0, cut1)
        L["dur"] = cut1 - cut0
        L["file"] = f"scene_{i}.wav"
        # word timings relative to the cut (for chunked subtitles)
        L["chars"] = [(al["characters"][k], starts[k] - cut0, ends[k] - cut0) for k in range(L["a"], L["b"] + 1)]
    json.dump(lines, open(f"{d}/lines.json", "w"), ensure_ascii=False, indent=1)
    for L in lines:
        print(v, L["sid"], f"{L['dur']:.2f}s", L["text"][:60])


def single(v, idx, speed):
    d = os.path.join(ROOT, v)
    lines = json.load(open(f"{d}/lines.json"))
    L = lines[idx]
    prev = lines[idx - 1]["text"] if idx > 0 else None
    nxt = lines[idx + 1]["text"] if idx + 1 < len(lines) else None
    audio, al = call(L["text"], prev, nxt, speed)
    open(f"{d}/scene_{idx}_re.mp3", "wb").write(audio)
    st, en = al["character_start_times_seconds"], al["character_end_times_seconds"]
    cut0, cut1 = max(0, st[0] - 0.05), en[-1] + 0.25
    to_wav(f"{d}/scene_{idx}_re.mp3", f"{d}/scene_{idx}.wav", cut0, cut1)
    L.update(dur=cut1 - cut0, chars=[(al["characters"][k], st[k] - cut0, en[k] - cut0) for k in range(len(st))])
    json.dump(lines, open(f"{d}/lines.json", "w"), ensure_ascii=False, indent=1)
    print(v, L["sid"], f"{L['dur']:.2f}s regenerated")


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--scene" in args:
        i = args.index("--scene")
        sp = float(args[args.index("--speed") + 1]) if "--speed" in args else 1.0
        single(args[0], int(args[i + 1]), sp)
    else:
        for v in args:
            full(v)
