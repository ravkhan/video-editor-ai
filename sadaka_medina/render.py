"""Render the Sadaka Medina promo: per-segment clips (grade, slow zoom, captions) then crossfade assembly.

Usage: python3 render.py <src_dir> <work_dir> <out.mp4>
"""
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
W, H = 1080, 1920


def run(cmd):
    print(" ".join(str(c) for c in cmd)[:300], flush=True)
    subprocess.run([str(c) for c in cmd], check=True)


def grade(d, zoom=0.05):
    # slow push-in, bright warm grade to match the light logo
    return (
        f"scale=w='{W}*(1+{zoom}*t/{d})':h=-2:eval=frame:flags=bicubic,"
        f"crop={W}:{H},setsar=1,fps=30,"
        "eq=contrast=1.02:brightness=0.03:saturation=1.08:gamma=1.10,"
        "colorbalance=rs=0.02:gs=0.01:bs=-0.03:rm=0.02:bm=-0.02:rh=0.02:bh=-0.02"
    )


def seg_key(i, seg, ov, work, fps):
    """Fingerprint of everything a segment depends on, so unchanged segments are not re-encoded."""
    h = hashlib.sha1(json.dumps([seg, fps, grade(seg["dur"])],
                                sort_keys=True, ensure_ascii=False).encode())
    h.update(Path(__file__).read_bytes())
    own = {"title": "title.png", "end": "end.png"}.get(seg.get("kind"), f"cap_{i:02d}.png")
    for f in (ov / own,
              work / "clean" / f"seg_{i:02d}.mp4", work / "clean" / f"seg_{i:02d}.wav"):
        if f.exists():
            st = f.stat()
            h.update(f"{f.name}:{st.st_size}:{st.st_mtime_ns}".encode() if f.suffix != ".png" else f.read_bytes())
    return h.hexdigest()


def render_segment(i, seg, src_dir, ov, work, fps):
    d = seg["dur"]
    out = work / f"seg_{i:02d}.mp4"
    key_file = work / f"seg_{i:02d}.key"
    key = seg_key(i, seg, ov, work, fps)
    if out.exists() and key_file.exists() and key_file.read_text() == key:
        print(f"seg {i:02d}: unchanged, reused", flush=True)
        return out
    src = Path(src_dir) / f"{seg['src']}.MOV"
    kind = seg.get("kind")
    clean_v = work / "clean" / f"seg_{i:02d}.mp4"   # face-blurred video (faces.py), already trimmed
    clean_a = work / "clean" / f"seg_{i:02d}.wav"   # voice-removed audio (voices.py), already trimmed
    if clean_v.exists():
        inputs = ["-t", d, "-i", clean_v]
    else:
        inputs = ["-ss", seg["start"], "-t", d, "-i", src]
    fc = f"[0:v]{grade(d)}[v0];"
    overlay = None
    if kind == "title":
        overlay = ov / "title.png"
    elif kind == "end":
        # blurred, brightened background for the light end card
        fc = (
            f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps=30,"
            "gblur=sigma=28,eq=brightness=0.06:saturation=0.8[v0];"
        )
        overlay = ov / "end.png"
    elif seg.get("caption"):
        overlay = ov / f"cap_{i:02d}.png"

    if overlay:
        inputs += ["-loop", "1", "-t", d, "-i", overlay]
        fin = 0.2 if kind else 0.3
        fc += (
            f"[1:v]format=rgba,fade=in:st={fin}:d=0.4:alpha=1"
            + (f",fade=out:st={d - 0.6}:d=0.3:alpha=1" if kind != "end" else "")
            + "[ov];"
            f"[v0][ov]overlay=x=0:y='max(0,50-(t-{fin})*200)':format=auto[v]"
        )
    else:
        fc += "[v0]null[v]"
    ai = len([x for x in inputs if x == "-i"])
    inputs += ["-t", d, "-i", clean_a]
    fc += f";[{ai}:a]aresample=48000,aformat=channel_layouts=stereo,afade=in:d=0.15,afade=out:st={d - 0.2}:d=0.2[a]"
    run(
        ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-r", fps,
         "-c:a", "pcm_s16le", out]
    )
    key_file.write_text(key)
    return out


def assemble(cfg, clips, ov, out):
    xf = cfg["xfade"]
    durs = [s["dur"] for s in cfg["segments"]]
    inputs = []
    for c in clips:
        inputs += ["-i", c]
    n = len(clips)
    trans = ["fade", "smoothleft", "fade", "slideup", "fade", "smoothright", "fade", "circleopen",
             "fade", "smoothleft", "fadeblack", "fade", "fadeblack"]
    fc = []
    prev_v, prev_a, t = "0:v", "0:a", durs[0]
    for k in range(1, n):
        off = t - xf
        tr = trans[(k - 1) % len(trans)]
        fc.append(f"[{prev_v}][{k}:v]xfade=transition={tr}:duration={xf}:offset={off:.3f}[vx{k}]")
        fc.append(f"[{prev_a}][{k}:a]acrossfade=d={xf}:c1=tri:c2=tri[ax{k}]")
        prev_v, prev_a = f"vx{k}", f"ax{k}"
        t = off + durs[k]
    total = t
    brand_on, brand_off = durs[0] - 0.2, total - durs[-1] + xf
    fc.append(f"movie={ov / 'brand.png'},format=rgba[br]")
    fc.append(f"[{prev_v}][br]overlay=0:0:enable='between(t,{brand_on:.2f},{brand_off:.2f})'[vb]")
    fc.append(f"[vb]fade=in:st=0:d=0.3,fade=out:st={total - 0.6:.2f}:d=0.6[vout]")
    fc.append(
        f"[{prev_a}]highpass=f=80,acompressor=threshold=-24dB:ratio=3:attack=20:release=250,"
        f"loudnorm=I=-18:TP=-1.5:LRA=9,afade=out:st={total - 0.8:.2f}:d=0.8[aout]"
    )
    run(
        ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
         "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
         "-profile:v", "high", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out]
    )
    print(f"total duration ~{total:.1f}s")


def main(src_dir, work_dir, out):
    cfg = json.loads((HERE / "edit.json").read_text(encoding="utf-8"))
    work = Path(work_dir)
    ov = work / "overlays"
    run([sys.executable, "-I", HERE / "make_overlays.py", HERE / "edit.json", ov])
    # segments are independent: encode them in parallel, skipping the ones whose inputs did not change
    with ThreadPoolExecutor(max_workers=3) as pool:
        clips = list(pool.map(lambda a: render_segment(a[0], a[1], src_dir, ov, work, cfg["fps"]),
                              enumerate(cfg["segments"])))
    assemble(cfg, clips, ov, out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
