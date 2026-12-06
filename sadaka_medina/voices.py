"""Remove distinct voices (so that no female voice remains) from each segment's audio.

Pitch-tracks the audio (normalized autocorrelation). Voiced stretches whose fundamental is in the
female/child range are replaced by a steep low-passed copy of the same audio (keeps the crowd rumble,
removes the voice), with short crossfades.

Usage: python voices.py <src_dir> <work_dir>  -> work/clean/seg_XX.wav + work/clean/voices_report.json
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR = 48000
F_LO, F_HI = 85.0, 450.0       # any clear voice (female, child and male): guarantees no female voice remains
VOICED_R = 0.40                # min normalized autocorrelation peak to call a frame voiced
MIN_RUN = 0.08                 # s; ignore shorter blips
PAD = 0.25                     # s added around each detected stretch
LP_HZ = 140.0
FULL = True                    # replace voices across the whole clip (no audible speech anywhere)


def load(src, start, dur):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(dur), "-i", str(src), "-vn",
         "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def pitch_track(mono, win=0.04, hop=0.01):
    # band-limit to 80-1000 Hz for pitch analysis
    spec = np.fft.rfft(mono)
    f = np.fft.rfftfreq(len(mono), 1 / SR)
    spec[(f < 80) | (f > 1000)] = 0
    x = np.fft.irfft(spec, len(mono))
    n, h = int(win * SR), int(hop * SR)
    lag_min, lag_max = int(SR / 450), int(SR / 70)
    times, f0s, rs = [], [], []
    rms_all = np.sqrt(np.mean(x ** 2)) + 1e-9
    for s in range(0, len(x) - n, h):
        fr = x[s:s + n] * np.hanning(n)
        e = np.sqrt(np.mean(fr ** 2))
        F = np.fft.rfft(fr, 2 * n)
        ac = np.fft.irfft(F * np.conj(F))[:n]
        if ac[0] <= 0 or e < 0.3 * rms_all:
            times.append(s / SR); f0s.append(0); rs.append(0); continue
        ac = ac / ac[0]
        # unbiased correction
        ac = ac / (1 - np.arange(n) / n)
        seg = ac[lag_min:lag_max]
        k = int(np.argmax(seg)) + lag_min
        r = ac[k]
        # prefer the shortest lag with a peak close to the max (avoid octave errors downward)
        for kk in range(lag_min, k):
            if ac[kk] > 0.9 * r and ac[kk] >= ac[kk - 1] and ac[kk] >= ac[kk + 1]:
                k, r = kk, ac[kk]
                break
        times.append(s / SR); f0s.append(SR / k); rs.append(r)
    return np.array(times), np.array(f0s), np.array(rs)


def high_voice_mask(times, f0, r, total):
    flag = (r > VOICED_R) & (f0 >= F_LO) & (f0 <= F_HI)
    runs, start = [], None
    for t, fl in zip(times, flag):
        if fl and start is None:
            start = t
        if not fl and start is not None:
            if t - start >= MIN_RUN:
                runs.append([start, t])
            start = None
    if start is not None and times[-1] - start >= MIN_RUN:
        runs.append([start, times[-1]])
    # pad + merge
    merged = []
    for a, b in runs:
        a, b = max(0, a - PAD), min(total, b + PAD)
        if merged and a <= merged[-1][1] + 0.2:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    return merged


def lowpass(stereo, hz):
    out = np.empty_like(stereo)
    for c in range(2):
        spec = np.fft.rfft(stereo[:, c])
        f = np.fft.rfftfreq(len(stereo), 1 / SR)
        g = 1 / (1 + (f / hz) ** 16)  # very steep roll-off
        out[:, c] = np.fft.irfft(spec * g, len(stereo))
    return out


def process(stereo, runs):
    lp = lowpass(stereo, LP_HZ) * 1.6
    m = np.zeros(len(stereo), np.float32)
    for a, b in runs:
        m[int(a * SR):int(b * SR)] = 1
    ramp = int(0.06 * SR)
    kern = np.hanning(2 * ramp + 1)
    kern /= kern.sum()
    m = np.clip(np.convolve(m, kern, mode="same"), 0, 1)[:, None]
    return stereo * (1 - m) + lp * m


def save(stereo, path):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
         "-c:a", "pcm_s16le", str(path)], input=np.clip(stereo, -1, 1).astype(np.float32).tobytes(), check=True)


def main(src_dir, work):
    cfg = json.loads((HERE / "edit.json").read_text(encoding="utf-8"))
    out = Path(work) / "clean"
    out.mkdir(parents=True, exist_ok=True)
    extra = json.loads((HERE / "blur_faces.json").read_text(encoding="utf-8")).get("mute_extra", {})
    report = {}
    for i, seg in enumerate(cfg["segments"]):
        st = load(Path(src_dir) / f"{seg['src']}.MOV", seg["start"], seg["dur"])
        t, f0, r = pitch_track(st.mean(axis=1))
        runs = high_voice_mask(t, f0, r, seg["dur"]) + extra.get(str(i), [])
        if FULL:
            # voices were found in nearly every clip; treat the whole clip uniformly so the bed is consistent
            runs = [[0.0, seg["dur"]]]
        save(process(st, runs), out / f"seg_{i:02d}.wav")
        cover = sum(b - a for a, b in runs)
        report[i] = {"src": seg["src"], "runs": [[round(a, 2), round(b, 2)] for a, b in runs],
                     "covered_s": round(cover, 2), "dur": seg["dur"]}
        print(i, seg["src"], report[i]["runs"], f"{cover:.1f}/{seg['dur']}s", flush=True)
    (out / "voices_report.json").write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3])
