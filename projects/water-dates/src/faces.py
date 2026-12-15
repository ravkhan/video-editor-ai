# -*- coding: utf-8 -*-
"""Find faces in the chosen shots and link them into tracks, for review and blurring.

usage: python3 faces.py detect   -> build/faces/<shot>.json + build/faces/review_<shot>.jpg
       (then list the women's track ids in BLUR in shots.py)
"""
import json, os, subprocess, sys
import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from shots import SHOTS, SRC_DIR, src_path

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
OUT = os.path.join(PROJ, "build", "faces")
MODEL = os.path.join(PROJ, "models", "yunet.onnx")
W, H = 720, 1280
UP = 1.6  # upscale before detection: faces in the crowd are small


def frames(path, a, b):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", path,
           "-vf", f"scale={W}:{H},fps=30", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)


def iou(a, b):
    ax, ay, aw, ah = a; bx, by, bw, bh = b
    x1, y1 = max(ax, bx), max(ay, by); x2, y2 = min(ax + aw, bx + bw), min(ay + ah, by + bh)
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    return inter / float(aw * ah + bw * bh - inter + 1e-6)


def detect_shot(name, src, a, b):
    det = cv2.FaceDetectorYN.create(MODEL, "", (int(W * UP), int(H * UP)), 0.55, 0.3, 5000)
    tracks, active = [], []
    thumbs = {}
    for fi, img in enumerate(frames(src_path(src), a, b)):
        big = cv2.resize(img, (int(W * UP), int(H * UP)))
        _, faces = det.detect(big)
        boxes = [] if faces is None else [tuple((f[:4] / UP).tolist()) + (float(f[14]),) for f in faces]
        used = set()
        for t in active:
            last = t["boxes"][-1]
            best, bi = 0.15, None
            for i, bx in enumerate(boxes):
                if i in used:
                    continue
                cx, cy = bx[0] + bx[2] / 2, bx[1] + bx[3] / 2
                lx, ly = last[1] + last[3] / 2, last[2] + last[4] / 2
                close = abs(cx - lx) < max(bx[2], last[3]) * 1.2 and abs(cy - ly) < max(bx[3], last[4]) * 1.2
                s = iou(bx[:4], last[1:5]) + (0.2 if close else 0)
                if s > best:
                    best, bi = s, i
            if bi is not None:
                used.add(bi); t["boxes"].append((fi,) + boxes[bi][:4]); t["miss"] = 0
            else:
                t["miss"] += 1
        active = [t for t in active if t["miss"] <= 12]
        for i, bx in enumerate(boxes):
            if i not in used:
                t = dict(id=len(tracks), boxes=[(fi,) + bx[:4]], miss=0)
                tracks.append(t); active.append(t)
        for t in tracks:
            f, x, y, w, h = t["boxes"][-1]
            if f == fi and (t["id"] not in thumbs or w * h > thumbs[t["id"]][0]):
                pad = 0.6
                x0, y0 = int(max(0, x - w * pad)), int(max(0, y - h * pad))
                x1, y1 = int(min(W, x + w * (1 + pad))), int(min(H, y + h * (1 + pad)))
                thumbs[t["id"]] = (w * h, cv2.resize(img[y0:y1, x0:x1], (150, 180)), fi)
    # drop one-frame blips
    tracks = [t for t in tracks if len(t["boxes"]) >= 3]
    json.dump([dict(id=t["id"], boxes=t["boxes"]) for t in tracks], open(f"{OUT}/{name}.json", "w"))
    tiles = []
    for t in tracks:
        _, im, fi = thumbs[t["id"]]
        im = im.copy()
        cv2.putText(im, f"{t['id']}", (4, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.putText(im, f"f{fi} n{len(t['boxes'])}", (4, 172), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
        tiles.append(im)
    if tiles:
        while len(tiles) % 10:
            tiles.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(tiles[i:i + 10]) for i in range(0, len(tiles), 10)]
        cv2.imwrite(f"{OUT}/review_{name}.jpg", np.vstack(rows))
    print(name, "tracks:", len(tracks))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[2:] if len(sys.argv) > 2 else None
    for name, src, a, b in SHOTS:
        if only and name not in only:
            continue
        detect_shot(name, src, a, b)
