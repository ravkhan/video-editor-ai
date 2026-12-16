# Voices <dir>/voice/lines.txt with the user's clone in ONE /with-timestamps request, cuts it into t1..tN.wav.
# Settings per CLAUDE.md: stability 0.6, similarity 1.0, style 0, speaker boost, speed 0.95. Key injected by the proxy.
import base64, json, os, subprocess, sys, requests
VOICE, MODEL = "sgwHGyYGkhvF8IVzPnUA", "eleven_multilingual_v2"
SET = dict(stability=0.6, similarity_boost=1.0, style=0.0, use_speaker_boost=True, speed=float(os.environ.get("SPEED", 0.95)))
d = os.path.join(sys.argv[1], "voice")
lines = [l for l in open(os.path.join(d, "lines.txt"), encoding="utf-8").read().splitlines() if l.strip()]
r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps", params=dict(output_format="mp3_44100_128"),
                  headers={"xi-api-key": "x"}, json=dict(text=" ".join(lines), model_id=MODEL, voice_settings=SET), timeout=300)
r.raise_for_status(); res = r.json()
open(os.path.join(d, "full.mp3"), "wb").write(base64.b64decode(res["audio_base64"]))
al = res["alignment"]; st, en = al["character_start_times_seconds"], al["character_end_times_seconds"]
spans, pos = [], 0
for t in lines: spans.append((st[pos], en[pos + len(t) - 1])); pos += len(t) + 1
for i, (t0, t1) in enumerate(spans):
    c0 = max(0, t0 - 0.08) if i == 0 else max(t0 - 0.12, (spans[i-1][1] + t0) / 2)
    c1 = en[-1] + 0.3 if i == len(spans) - 1 else min(t1 + 0.25, (t1 + spans[i+1][0]) / 2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(d, "full.mp3"), "-ss", f"{c0:.3f}", "-to", f"{c1:.3f}",
                    "-ar", "44100", "-ac", "1", os.path.join(d, f"t{i+1}.wav")], check=True)
    print(i + 1, f"{c1 - c0:.2f}s", lines[i][:50])
