# -*- coding: utf-8 -*-
"""Render each chosen shot at 1080x1920 with the women's faces blurred and a light grade.

usage: python3 blur.py [shot ...]  -> build/shots/<shot>.mp4
"""
import json, os, subprocess, sys
import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from shots import SHOTS, BLUR, BLUR_KEEP, src_path
from faces import frames, W, H, OUT as FACES

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(PROJ, "build", "shots")
GRADE = "eq=contrast=1.05:saturation=1.0:brightness=0.01,colorbalance=rm=0.02:bm=-0.02"
PAD_FR = 8  # keep blurring this many frames before/after a track


def boxes_per_frame(name, nframes):
    want = BLUR.get(name)
    per = [[] for _ in range(nframes)]
    if not want:
        return per
    tracks = json.load(open(f"{FACES}/{name}.json"))
    if want == "all_except":
        keep = BLUR_KEEP.get(name, set())
        tracks = [t for t in tracks if t["id"] not in keep]
    else:
        tracks = [t for t in tracks if t["id"] in want]
    for t in tracks:
        bx = sorted(t["boxes"])
        fr = [b[0] for b in bx]
        arr = np.array([b[1:5] for b in bx], float)
        for f in range(max(0, fr[0] - PAD_FR), min(nframes, fr[-1] + PAD_FR + 1)):
            v = [np.interp(f, fr, arr[:, k]) for k in range(4)]
            per[f].append(v)
    return per


def render(name, src, a, b):
    imgs = list(frames(src_path(src), a, b))
    per = boxes_per_frame(name, len(imgs))
    os.makedirs(OUT, exist_ok=True)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                            "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                            "-vf", f"scale=1080:1920:flags=lanczos,{GRADE},format=yuv420p",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "15", f"{OUT}/{name}.mp4"],
                           stdin=subprocess.PIPE)
    for img, bxs in zip(imgs, per):
        img = img.copy()
        for x, y, w, h in bxs:
            cx, cy = x + w / 2, y + h / 2
            rw, rh = w * 0.95, h * 1.15           # ellipse radii: whole face incl. scarf edge
            x0, y0 = int(max(0, cx - rw * 1.3)), int(max(0, cy - rh * 1.3))
            x1, y1 = int(min(W, cx + rw * 1.3)), int(min(H, cy + rh * 1.3))
            if x1 <= x0 or y1 <= y0:
                continue
            roi = img[y0:y1, x0:x1]
            k = max(15, int(max(w, h) * 0.6) | 1)
            blurred = cv2.GaussianBlur(roi, (k, k), 0)
            blurred = cv2.GaussianBlur(blurred, (k, k), 0)
            mask = np.zeros(roi.shape[:2], np.float32)
            cv2.ellipse(mask, (int(cx - x0), int(cy - y0)), (int(rw), int(rh)), 0, 0, 360, 1.0, -1)
            mask = cv2.GaussianBlur(mask, (21, 21), 0)[..., None]
            img[y0:y1, x0:x1] = (blurred * mask + roi * (1 - mask)).astype(np.uint8)
        enc.stdin.write(img.tobytes())
    enc.stdin.close(); enc.wait()
    print(name, len(imgs), "frames,", sum(1 for p in per if p), "with blur")


if __name__ == "__main__":
    only = sys.argv[1:]
    for name, src, a, b in SHOTS:
        if not only or name in only:
            render(name, src, a, b)
