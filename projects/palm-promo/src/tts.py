# -*- coding: utf-8 -*-
"""Voice for the palm promo reel (variant A): one /with-timestamps request, cut by scene."""
import base64, json, os, subprocess, requests
VOICE, MODEL = "sgwHGyYGkhvF8IVzPnUA", "eleven_multilingual_v2"
SET = dict(stability=0.6, similarity_boost=1.0, style=0.0, use_speaker_boost=True, speed=0.95)
LINES = [
    "Поса́дка па́льм. Са́дака́ джа́рия — награ́да, кото́рая не прекраща́ется.",
    "Проро́к саллаллаху алейхи вассалям сказа́л: е́сли с де́рева мусульма́нина пое́ст пти́ца, челове́к или живо́тное, э́то са́дака́.",
    "Па́льма живёт деся́тки лет. Ка́ждый фи́ник с неё — ва́ша са́дака́.",
    "Вы пи́шете нам, мы сажа́ем па́льму с ва́шим наме́рением и присыла́ем видеоотчёт.",
    "Оста́вьте по́сле себя́ живу́ю са́даку́. Напиши́те «Па́льма» в дире́кт.",
]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "tts"); os.makedirs(OUT, exist_ok=True)
text = " ".join(LINES)
r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps",
                  params=dict(output_format="mp3_44100_128"), headers={"xi-api-key": "x"},
                  json=dict(text=text, model_id=MODEL, voice_settings=SET), timeout=300)
r.raise_for_status(); d = r.json()
open(f"{OUT}/full.mp3", "wb").write(base64.b64decode(d["audio_base64"]))
al = d["alignment"]; st, en = al["character_start_times_seconds"], al["character_end_times_seconds"]
res, pos = [], 0
for t in LINES:
    a, b = pos, pos + len(t) - 1
    res.append(dict(text=t, t0=st[a], t1=en[b])); pos += len(t) + 1
for i, L in enumerate(res):
    c0 = 0 if i == 0 else max(L["t0"] - 0.12, (res[i-1]["t1"] + L["t0"]) / 2)
    c1 = en[-1] + 0.3 if i == len(res) - 1 else min(L["t1"] + 0.25, (L["t1"] + res[i+1]["t0"]) / 2)
    L.update(cut0=c0, cut1=c1, dur=c1 - c0)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/full.mp3", "-ss", f"{c0:.3f}", "-to", f"{c1:.3f}",
                    "-ar", "48000", "-ac", "1", f"{OUT}/line_{i}.wav"], check=True)
    print(i, f"{L['dur']:.2f}s", L["text"][:50])
json.dump(res, open(f"{OUT}/lines.json", "w"), ensure_ascii=False, indent=1)
