"""Face detection + tracking for the segments used in the edit, and blurring of selected tracks.

detect: python faces.py detect <src_dir> <work_dir> <yunet.onnx>
    -> work/faces/seg_XX.json (tracks) and work/faces/seg_XX_tracks.jpg (one crop per track, labelled)
blur:   python faces.py blur <src_dir> <work_dir>
    -> work/clean/seg_XX.mp4 for segments listed in blur_faces.json (video only, 1080x1920)
"""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
W, H = 1080, 1920
DET_SCALE = 0.5  # detect on 540x960 (faster, plenty for close faces); small faces handled by upscaled pass


def frames(src, start, dur):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(dur), "-i", str(src),
           "-vf", f"scale={W}:{H},fps=30", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    p.wait()


def iou(a, b):
    ax2, ay2, bx2, by2 = a[0] + a[2], a[1] + a[3], b[0] + b[2], b[1] + b[3]
    iw = max(0, min(ax2, bx2) - max(a[0], b[0]))
    ih = max(0, min(ay2, by2) - max(a[1], b[1]))
    inter = iw * ih
    return inter / (a[2] * a[3] + b[2] * b[3] - inter + 1e-6)


def center_dist(a, b):
    return np.hypot(a[0] + a[2] / 2 - b[0] - b[2] / 2, a[1] + a[3] / 2 - b[1] - b[3] / 2) / max(a[2], b[2])


def detect(src_dir, work, model):
    cfg = json.loads((HERE / "edit.json").read_text(encoding="utf-8"))
    out = Path(work) / "faces"
    out.mkdir(parents=True, exist_ok=True)
    det = cv2.FaceDetectorYN.create(model, "", (W, H), score_threshold=0.6, nms_threshold=0.3, top_k=50)
    for i, seg in enumerate(cfg["segments"]):
        src = Path(src_dir) / f"{seg['src']}.MOV"
        tracks = []  # {id, boxes: {frame: [x,y,w,h]}, best: (area, frame_idx, crop)}
        crops = {}
        for fi, fr in enumerate(frames(src, seg["start"], seg["dur"])):
            _, faces = det.detect(fr)
            faces = [] if faces is None else faces
            for f in faces:
                b = [float(v) for v in f[:4]]
                if b[2] < 18:
                    continue
                best, bs = None, 0
                for t in tracks:
                    lf = max(t["boxes"])
                    if fi - lf > 20:
                        continue
                    lb = t["boxes"][lf]
                    s = iou(b, lb)
                    if s < 0.05 and center_dist(b, lb) < 1.2:
                        s = 0.05
                    if s > bs:
                        best, bs = t, s
                if best is None:
                    best = {"id": len(tracks), "boxes": {}}
                    tracks.append(best)
                best["boxes"][fi] = b
                area = b[2] * b[3]
                if area > crops.get(best["id"], (0,))[0]:
                    x, y, w, h = [int(v) for v in b]
                    pad = int(0.6 * w)
                    crop = fr[max(0, y - pad):y + h + pad, max(0, x - pad):x + w + pad].copy()
                    crops[best["id"]] = (area, fi, crop)
        tracks = [t for t in tracks if len(t["boxes"]) >= 3]
        (out / f"seg_{i:02d}.json").write_text(json.dumps(
            [{"id": t["id"], "boxes": t["boxes"]} for t in tracks]))
        tiles = []
        for t in tracks:
            _, fi, crop = crops[t["id"]]
            tile = cv2.resize(crop, (200, 200)) if crop.size else np.zeros((200, 200, 3), np.uint8)
            cv2.rectangle(tile, (0, 0), (200, 34), (0, 0, 0), -1)
            cv2.putText(tile, f"#{t['id']} n{len(t['boxes'])}", (6, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            tiles.append(tile)
        if tiles:
            rows = [np.hstack(tiles[k:k + 8] + [np.zeros((200, 200, 3), np.uint8)] * (8 - len(tiles[k:k + 8])))
                    for k in range(0, len(tiles), 8)]
            cv2.imwrite(str(out / f"seg_{i:02d}_tracks.jpg"), np.vstack(rows))
        print(f"seg {i:02d} {seg['src']}: {len(tracks)} tracks", flush=True)


def interp_boxes(boxes, n, hold=12):
    """Per-frame boxes from sparse detections: linear interpolation in gaps, hold a few frames at ends."""
    ks = sorted(int(k) for k in boxes)
    res = {}
    for a, b in zip(ks, ks[1:]):
        ba, bb = np.array(boxes[str(a)]), np.array(boxes[str(b)])
        for f in range(a, b + 1):
            r = (f - a) / (b - a)
            res[f] = (1 - r) * ba + r * bb
    for f in range(max(0, ks[0] - hold), ks[0]):
        res[f] = np.array(boxes[str(ks[0])])
    for f in range(ks[-1], min(n, ks[-1] + hold + 1)):
        res[f] = np.array(boxes[str(ks[-1])])
    return res


def blur_face(fr, b, scale=1.7):
    x, y, w, h = b
    cx, cy = x + w / 2, y + h / 2 - 0.05 * h
    rw, rh = w * scale / 2, h * scale * 1.15 / 2
    x0, y0 = int(max(0, cx - rw)), int(max(0, cy - rh))
    x1, y1 = int(min(W, cx + rw)), int(min(H, cy + rh))
    if x1 - x0 < 4 or y1 - y0 < 4:
        return
    roi = fr[y0:y1, x0:x1]
    k = max(15, int(w * 0.45) | 1)
    small = cv2.resize(roi, (max(1, (x1 - x0) // 10), max(1, (y1 - y0) // 10)), interpolation=cv2.INTER_AREA)
    blurred = cv2.GaussianBlur(cv2.resize(small, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR), (k, k), 0)
    mask = np.zeros((y1 - y0, x1 - x0), np.float32)
    cv2.ellipse(mask, ((x1 - x0) // 2, (y1 - y0) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, 1.0, -1)
    mask = cv2.GaussianBlur(mask, (31, 31), 0)[..., None]
    fr[y0:y1, x0:x1] = (roi * (1 - mask) + blurred * mask).astype(np.uint8)


def blur(src_dir, work):
    cfg = json.loads((HERE / "edit.json").read_text(encoding="utf-8"))
    sel = json.loads((HERE / "blur_faces.json").read_text(encoding="utf-8"))
    manual = sel.get("manual", {})
    out = Path(work) / "clean"
    out.mkdir(parents=True, exist_ok=True)
    for key in sorted(set(sel["tracks"]) | set(manual)):
        i = int(key)
        seg = cfg["segments"][i]
        n = int(round(seg["dur"] * 30))
        tracks = {t["id"]: t for t in json.loads((Path(work) / "faces" / f"seg_{i:02d}.json").read_text())}
        per_frame = []
        for tid in sel["tracks"].get(key, []):
            per_frame.append(interp_boxes(tracks[tid]["boxes"], n))
        for m in manual.get(key, []):  # {"keys": {frame: [x,y,w,h]}}
            per_frame.append(interp_boxes({str(k): v for k, v in m["keys"].items()}, n, hold=0))
        src = Path(src_dir) / f"{seg['src']}.MOV"
        dst = out / f"seg_{i:02d}.mp4"
        enc = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30",
             "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", str(dst)],
            stdin=subprocess.PIPE)
        for fi, fr in enumerate(frames(src, seg["start"], seg["dur"])):
            fr = fr.copy()
            for pf in per_frame:
                if fi in pf:
                    blur_face(fr, pf[fi])
            enc.stdin.write(fr.tobytes())
        enc.stdin.close()
        enc.wait()
        print(f"blurred seg {i:02d}", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "detect":
        detect(*sys.argv[2:5])
    else:
        blur(*sys.argv[2:4])
