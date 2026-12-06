"""Bright, compact umbrella variants (Prophet's Mosque umbrella) for the avatar/logo.

Usage: python umbrella_variants.py <out_dir>  -> var1..var4 avatar SVGs
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from textpath import text_path  # noqa: E402

RUQAA = str(HERE / "fonts" / "ArefRuqaa.ttf")

EMERALD = "#0E7A53"
EMERALD_DEEP = "#05432C"
GOLD = "#F2C14E"
GOLD_LIGHT = "#FFE08A"
GOLD_DEEP = "#C98F1C"
WHITE = "#FFFFFF"
IVORY = "#FFF8E8"
TURQ = "#29B6E8"
TURQ_DEEP = "#1279B0"
BROWN = "#8B4A22"
LINE = "#9A6A12"

DEFS = f"""<defs>
  <radialGradient id="bgE" cx="0.5" cy="0.4" r="0.75">
    <stop offset="0" stop-color="#14A06C"/><stop offset="1" stop-color="{EMERALD_DEEP}"/>
  </radialGradient>
  <radialGradient id="bgG" cx="0.5" cy="0.4" r="0.8">
    <stop offset="0" stop-color="{GOLD_LIGHT}"/><stop offset="1" stop-color="{GOLD_DEEP}"/>
  </radialGradient>
  <linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{GOLD_LIGHT}"/><stop offset="1" stop-color="{GOLD}"/>
  </linearGradient>
  <linearGradient id="gm" gradientUnits="userSpaceOnUse" x1="-50" y1="0" x2="50" y2="0">
    <stop offset="0" stop-color="{GOLD_DEEP}"/><stop offset="0.5" stop-color="{GOLD_LIGHT}"/>
    <stop offset="1" stop-color="{GOLD_DEEP}"/>
  </linearGradient>
  <linearGradient id="win" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#7FD8FF"/><stop offset="1" stop-color="{TURQ_DEEP}"/>
  </linearGradient>
  <linearGradient id="membrane" gradientUnits="userSpaceOnUse" x1="0" y1="-230" x2="0" y2="0">
    <stop offset="0" stop-color="{WHITE}"/><stop offset="1" stop-color="#FFEFC2"/>
  </linearGradient>
</defs>"""


def wavy(points, amp=8, per=30):
    d = f"M{points[0][0]:.1f},{points[0][1]:.1f}"
    for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / per))
        nx, ny = (y1 - y0) / L, -(x1 - x0) / L
        for k in range(n):
            bx, by = x0 + (x1 - x0) * (k + 1) / n, y0 + (y1 - y0) * (k + 1) / n
            ax, ay = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
            d += f" Q{(ax + bx) / 2 + nx * amp:.1f},{(ay + by) / 2 + ny * amp:.1f} {bx:.1f},{by:.1f}"
    return d + " Z"


def lantern_column(col_h=200, w=36, detail=EMERALD_DEEP):
    """Lantern with turquoise windows, brown band, short golden column. Starts at y=0 (neck)."""
    top = (f'<path d="M{-w - 8},-4 L{w + 8},-4 L{w + 3},10 L{-w - 3},10 Z" fill="url(#gm)" stroke="{LINE}" stroke-width="1.5"/>'
           f'<rect x="{-w}" y="10" width="{2 * w}" height="74" rx="4" fill="url(#gm)" stroke="{LINE}" stroke-width="1.5"/>'
           f'<rect x="{-w + 8}" y="19" width="{w * 0.45:.1f}" height="56" rx="3" fill="url(#win)"/>'
           f'<rect x="{w - 8 - w * 0.45:.1f}" y="19" width="{w * 0.45:.1f}" height="56" rx="3" fill="url(#win)"/>'
           f'<rect x="-{w * 0.3:.1f}" y="19" width="{w * 0.6:.1f}" height="56" rx="3" fill="url(#win)"/>'
           f'<rect x="{-w - 2}" y="84" width="{2 * w + 4}" height="20" fill="{BROWN}"/>')
    y0, y1 = 104, 104 + col_h
    col = (f'<path d="M{-w + 6},{y0} L{w - 6},{y0} L{w - 9},{y1} L{-w + 9},{y1} Z" fill="url(#gm)" stroke="{LINE}" stroke-width="1.5"/>'
           f'<path d="M{-w + 16},{y0 + 10} L{w - 16},{y0 + 10} L{w - 18},{y1 - 10} L{-w + 18},{y1 - 10} Z" fill="none" stroke="{LINE}" stroke-width="1.3" opacity="0.7"/>'
           f'<path d="M{-w + 4},{y1} L{w - 4},{y1} L{w + 16},{y1 + 20} L{w + 16},{y1 + 32} L{-w - 16},{y1 + 32} L{-w - 16},{y1 + 20} Z" fill="url(#gm)" stroke="{LINE}" stroke-width="1.5"/>')
    return top + col


def fan(cx, cy, r_in, r_out, n=9, petals=7, petal_len=None):
    petal_len = petal_len or r_in - 10
    out = []
    zig = [(cx + (r_out if k % 2 else r_in) * math.cos(math.pi + math.pi * k / (2 * n)),
            cy + (r_out if k % 2 else r_in) * math.sin(math.pi + math.pi * k / (2 * n))) for k in range(2 * n + 1)]
    out.append(f'<path d="M' + " L".join(f"{x:.1f},{y:.1f}" for x, y in zig) +
               f'" fill="{WHITE}" stroke="{GOLD_DEEP}" stroke-width="2.4" stroke-linejoin="round"/>')
    for k in range(n):
        a = math.pi + math.pi * (2 * k + 1) / (2 * n)
        out.append(f'<circle cx="{cx + (r_in + (r_out - r_in) * 0.42) * math.cos(a):.1f}" '
                   f'cy="{cy + (r_in + (r_out - r_in) * 0.42) * math.sin(a):.1f}" r="4" fill="{EMERALD}"/>')
    for k in range(petals):
        a = math.pi + math.pi * (k + 0.5) / petals
        tx, ty = cx + petal_len * math.cos(a), cy + petal_len * math.sin(a)
        w = 0.24
        l1 = (cx + petal_len * 0.55 * math.cos(a - w), cy + petal_len * 0.55 * math.sin(a - w))
        l2 = (cx + petal_len * 0.55 * math.cos(a + w), cy + petal_len * 0.55 * math.sin(a + w))
        out.append(f'<path d="M{cx},{cy} Q{l1[0]:.1f},{l1[1]:.1f} {tx:.1f},{ty:.1f} Q{l2[0]:.1f},{l2[1]:.1f} {cx},{cy} Z" '
                   f'fill="url(#g)" stroke="{GOLD_DEEP}" stroke-width="1.4"/>')
    return "".join(out)


# ---------- Variant 1: compact enamel (keychain, cleaned up) ----------
def v1():
    pts = [(-215, -245), (215, -245), (290, -150), (175, -4), (-175, -4), (-290, -150)]
    cy = -125
    inner = [(x * 0.9, cy + (y - cy) * 0.9) for x, y in pts]
    return (f'<path d="{wavy(pts)}" fill="{IVORY}" stroke="url(#g)" stroke-width="12" stroke-linejoin="round"/>'
            f'<path d="{wavy(inner, amp=6)}" fill="none" stroke="{GOLD}" stroke-width="3"/>'
            + fan(0, -12, 95, 140, n=9, petals=7) + lantern_column(115))


# ---------- Variant 2: rosette, the umbrella seen from directly below ----------
def v2():
    R, n = 300, 16
    d = ""
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p0 = (R * math.cos(a0), R * math.sin(a0))
        p1 = (R * math.cos(a1), R * math.sin(a1))
        am = (a0 + a1) / 2
        q = ((R - 26) * math.cos(am), (R - 26) * math.sin(am))
        d += (f"M{p0[0]:.1f},{p0[1]:.1f}" if k == 0 else "") + f" Q{q[0]:.1f},{q[1]:.1f} {p1[0]:.1f},{p1[1]:.1f}"
    d += " Z"
    ribs = "".join(f'<path d="M0,0 L{R * math.cos(2 * math.pi * k / n):.1f},{R * math.sin(2 * math.pi * k / n):.1f}" '
                   f'stroke="{GOLD}" stroke-width="3"/>' for k in range(n))
    star = []
    for k in range(2 * n):
        r = 205 if k % 2 == 0 else 160
        a = math.pi * k / n
        star.append(f"{r * math.cos(a):.1f},{r * math.sin(a):.1f}")
    dots = "".join(f'<circle cx="{182 * math.cos(math.pi * (2 * k + 1) / (2 * n) * 2):.1f}" '
                   f'cy="{182 * math.sin(math.pi * (2 * k + 1) / (2 * n) * 2):.1f}" r="5" fill="{EMERALD}"/>' for k in range(n))
    inner = []
    for k in range(2 * n):
        r = 135 if k % 2 == 0 else 60
        a = math.pi * k / n + math.pi / (2 * n)
        inner.append(f"{r * math.cos(a):.1f},{r * math.sin(a):.1f}")
    octa = " ".join(f"{48 * math.cos(math.pi / 8 + k * math.pi / 4):.1f},{48 * math.sin(math.pi / 8 + k * math.pi / 4):.1f}"
                    for k in range(8))
    octa2 = " ".join(f"{30 * math.cos(math.pi / 8 + k * math.pi / 4):.1f},{30 * math.sin(math.pi / 8 + k * math.pi / 4):.1f}"
                     for k in range(8))
    return (f'<path d="{d}" fill="{IVORY}" stroke="url(#g)" stroke-width="12" stroke-linejoin="round"/>'
            + ribs
            + f'<polygon points="{" ".join(star)}" fill="{WHITE}" stroke="{GOLD_DEEP}" stroke-width="2.4"/>' + dots
            + f'<polygon points="{" ".join(inner)}" fill="url(#g)" stroke="{GOLD_DEEP}" stroke-width="1.6"/>'
            + f'<polygon points="{octa}" fill="url(#gm)" stroke="{LINE}" stroke-width="2"/>'
            + f'<polygon points="{octa2}" fill="url(#win)"/>')


# ---------- Variant 5: rosette in perspective on its column ----------
def v5():
    return (f'<g transform="translate(0,-70) scale(1,0.42)">{v2()}</g>'
            f'<path d="M0,-70 L0,-4" stroke="{GOLD}" stroke-width="10"/>' + lantern_column(130, w=34))


# ---------- Variant 3: open funnel, white membrane with golden ribs ----------
def v3():
    tips = [-290 + 72.5 * k for k in range(9)]
    top = -225
    sc = "".join(f" Q{(a + b) / 2},{top + 30} {b},{top}" for a, b in zip(tips, tips[1:]))
    canopy = f"M-14,0 C-40,-80 -160,-140 {tips[0]},{top + 6} L{tips[0] + 6},{top}{sc} L{tips[-1]},{top + 6} C160,-140 40,-80 14,0 Z"
    rim = f"M{tips[0] + 6},{top}{sc}"
    ribs = "".join(f'<path d="M0,-4 C{x * 0.08:.1f},-90 {x * 0.55:.1f},-160 {x:.1f},{top + 2}" stroke="{GOLD}" '
                   f'stroke-width="3.2" fill="none"/>' for x in tips[1:-1])
    return (f'<path d="{canopy}" fill="url(#membrane)" stroke="url(#g)" stroke-width="6" stroke-linejoin="round"/>'
            + ribs + f'<path d="{rim}" fill="none" stroke="{GOLD_DEEP}" stroke-width="5"/>'
            + lantern_column(120, w=32))


def avatar(umb, neck_y, scale, bg="url(#bgE)", word_fill="url(#g)", ring=GOLD_LIGHT, word_y=915, word_size=170):
    S = 1080
    word, _ = text_path(RUQAA, "صدقة", word_size, 540, word_y)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}" width="{S}" height="{S}">{DEFS}'
            f'<rect width="{S}" height="{S}" fill="{bg}"/>'
            f'<circle cx="540" cy="540" r="510" fill="none" stroke="{ring}" stroke-width="5"/>'
            f'<g transform="translate(540,{neck_y}) scale({scale})">{umb}</g>'
            f'<path d="{word}" fill="{word_fill}"/></svg>')


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    files = {
        "var1_enamel": avatar(v1(), 480, 1.0, word_y=880),
        "var2_rosette": avatar(v2(), 445, 0.86, word_y=885, word_size=160),
        "var3_funnel": avatar(v3(), 490, 1.0, word_y=880),
        "var4_gold": avatar(v1(), 480, 1.0, bg="url(#bgG)", word_fill=EMERALD_DEEP, ring=EMERALD_DEEP, word_y=880),
        "var5_perspective": avatar(v5(), 430, 1.15, word_y=880),
    }
    for name, s in files.items():
        (out / f"{name}.svg").write_text(s, encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
