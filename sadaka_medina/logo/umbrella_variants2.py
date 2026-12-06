"""Round 3 of umbrella avatars: photo-based (keychain cut-out, real Medina umbrellas) and two new vector ideas.

Usage: python umbrella_variants2.py <out_dir>  -> var6_keychain_green … var10_icon.svg
"""
import base64
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from textpath import text_path  # noqa: E402
from umbrella_logo import RUQAA, INTER_SB  # noqa: E402

S = 1080
EMERALD = "#0E7A53"
EMERALD_DEEP = "#064A33"
GOLD = "#F2C14E"
GOLD_LIGHT = "#FFE29A"
GOLD_DARK = "#B8862B"
IVORY = "#FFF8E7"
TURQ = "#29B6E8"
BROWN = "#8B4A22"

DEFS = f"""<defs>
  <radialGradient id="bg" cx="0.5" cy="0.36" r="0.8">
    <stop offset="0" stop-color="#14A06C"/><stop offset="1" stop-color="{EMERALD_DEEP}"/>
  </radialGradient>
  <radialGradient id="cream" cx="0.5" cy="0.4" r="0.8">
    <stop offset="0" stop-color="#FFFDF6"/><stop offset="1" stop-color="#F3E6C4"/>
  </radialGradient>
  <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{GOLD_LIGHT}"/><stop offset="1" stop-color="{GOLD}"/>
  </linearGradient>
  <linearGradient id="goldH" gradientUnits="userSpaceOnUse" x1="-60" y1="0" x2="60" y2="0">
    <stop offset="0" stop-color="{GOLD_DARK}"/><stop offset="0.5" stop-color="{GOLD_LIGHT}"/>
    <stop offset="1" stop-color="{GOLD_DARK}"/>
  </linearGradient>
  <linearGradient id="shade" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0.45" stop-color="{EMERALD_DEEP}" stop-opacity="0"/>
    <stop offset="0.78" stop-color="{EMERALD_DEEP}" stop-opacity="0.85"/>
    <stop offset="1" stop-color="{EMERALD_DEEP}" stop-opacity="1"/>
  </linearGradient>
  <clipPath id="circ"><circle cx="540" cy="540" r="540"/></clipPath>
  <filter id="drop" x="-20%" y="-20%" width="140%" height="140%">
    <feDropShadow dx="0" dy="14" stdDeviation="16" flood-color="#000" flood-opacity="0.35"/>
  </filter>
</defs>"""


def img(path, x, y, w, h, extra=""):
    data = base64.b64encode(Path(path).read_bytes()).decode()
    return (f'<image href="data:image/png;base64,{data}" x="{x}" y="{y}" width="{w}" height="{h}" '
            f'preserveAspectRatio="xMidYMid meet" {extra}/>')


def svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}" width="{S}" height="{S}">'
            f"{DEFS}{body}</svg>")


def word(fill, size=170, y=965):
    d, _ = text_path(RUQAA, "صدقة", size, 540, y)
    return f'<path d="{d}" fill="{fill}"/>'


def ring(color, r=512, w=6):
    return f'<circle cx="540" cy="540" r="{r}" fill="none" stroke="{color}" stroke-width="{w}"/>'


KEY = HERE / "assets" / "keychain_cutout.png"
PHOTO = HERE / "assets" / "medina_umbrellas.png"


def keychain(bg, text_fill, ring_col):
    # cut-out is 904x1068 → fit into 560 high
    h = 600
    w = h * 904 / 1068
    return svg(f'<rect width="{S}" height="{S}" fill="{bg}"/>' + ring(ring_col)
               + img(KEY, 540 - w / 2 + 10, 140, w, h, 'filter="url(#drop)"') + word(text_fill, 165, 948))


def photo():
    return svg(f'<g clip-path="url(#circ)">' + img(PHOTO, 0, 0, S, S)
               + f'<rect width="{S}" height="{S}" fill="url(#shade)"/></g>'
               + ring(GOLD, 520, 10) + word("url(#gold)", 175, 975))


def rosette():
    """Umbrella seen straight from below: 12 scalloped panels, gold ribs, lantern in the centre."""
    cx, cy, R = 540, 450, 340
    n = 12
    pts = []
    for k in range(n):
        a0 = 2 * math.pi * k / n - math.pi / 2
        a1 = 2 * math.pi * (k + 1) / n - math.pi / 2
        am = (a0 + a1) / 2
        p1 = (cx + R * math.cos(a1), cy + R * math.sin(a1))
        m = (cx + (R - 48) * math.cos(am), cy + (R - 48) * math.sin(am))
        pts.append((p1, m))
    start = (cx + R * math.cos(-math.pi / 2), cy + R * math.sin(-math.pi / 2))
    d = f"M{start[0]:.1f},{start[1]:.1f}" + "".join(
        f" Q{m[0]:.1f},{m[1]:.1f} {p[0]:.1f},{p[1]:.1f}" for p, m in pts) + " Z"
    parts = [f'<rect width="{S}" height="{S}" fill="url(#bg)"/>', ring(GOLD, 515, 5),
             f'<path d="{d}" fill="{GOLD}" transform="translate(0,10)" opacity="0.35"/>',
             f'<path d="{d}" fill="{IVORY}" stroke="{GOLD}" stroke-width="9" stroke-linejoin="round"/>']
    # alternating turquoise panels with diamond motifs
    for k in range(n):
        a0 = 2 * math.pi * k / n - math.pi / 2
        a1 = 2 * math.pi * (k + 1) / n - math.pi / 2
        am = (a0 + a1) / 2
        r1 = R - 70
        tri = (f"M{cx + 70 * math.cos(am):.1f},{cy + 70 * math.sin(am):.1f} "
               f"L{cx + r1 * math.cos(a0 + 0.06):.1f},{cy + r1 * math.sin(a0 + 0.06):.1f} "
               f"L{cx + r1 * math.cos(a1 - 0.06):.1f},{cy + r1 * math.sin(a1 - 0.06):.1f} Z")
        if k % 2 == 0:
            parts.append(f'<path d="{tri}" fill="{TURQ}" fill-opacity="0.9"/>')
        dm = R - 150
        dx, dy = cx + dm * math.cos(am), cy + dm * math.sin(am)
        ux, uy = math.cos(am), math.sin(am)
        px, py = -uy, ux
        parts.append(f'<path d="M{dx + ux * 28:.1f},{dy + uy * 28:.1f} L{dx + px * 14:.1f},{dy + py * 14:.1f} '
                     f'L{dx - ux * 28:.1f},{dy - uy * 28:.1f} L{dx - px * 14:.1f},{dy - py * 14:.1f} Z" '
                     f'fill="{EMERALD if k % 2 else IVORY}" stroke="{GOLD_DARK}" stroke-width="2"/>')
        parts.append(f'<path d="M{cx},{cy} L{cx + R * math.cos(a0):.1f},{cy + R * math.sin(a0):.1f}" '
                     f'stroke="{GOLD_DARK}" stroke-width="4"/>')
    # lantern hub
    parts += [f'<circle cx="{cx}" cy="{cy}" r="78" fill="url(#gold)" stroke="{GOLD_DARK}" stroke-width="4"/>',
              f'<circle cx="{cx}" cy="{cy}" r="52" fill="{EMERALD_DEEP}"/>',
              f'<circle cx="{cx}" cy="{cy}" r="34" fill="{TURQ}"/>',
              f'<circle cx="{cx}" cy="{cy}" r="12" fill="{GOLD_LIGHT}"/>']
    parts.append(word("url(#gold)", 160, 975))
    return svg("".join(parts))


def umbrella_icon():
    """Bold flat icon: wide funnel canopy with four scallops, lantern, column — gold on emerald."""
    top, edge = 190, 520
    lx, rx = 170, 910
    n = 4
    seg = (rx - lx) / n
    scal = "".join(f" Q{lx + seg * (k + 0.5):.1f},{top + 70} {lx + seg * (k + 1):.1f},{top}" for k in range(n))
    canopy = f"M540,{edge} C480,{edge - 120} 260,{top + 90} {lx},{top}{scal} C820,{top + 90} 600,{edge - 120} 540,{edge} Z"
    ribs = "".join(f'<path d="M540,{edge - 10} Q{540 + (x - 540) * 0.45:.1f},{top + 160} {x:.1f},{top + 14}" '
                   f'stroke="{EMERALD_DEEP}" stroke-width="7" fill="none" stroke-linecap="round"/>'
                   for x in (lx + seg, 540, rx - seg))
    lantern = (f'<path d="M500,520 L580,520 L572,540 L508,540 Z" fill="url(#gold)"/>'
               f'<rect x="506" y="540" width="68" height="92" rx="6" fill="url(#gold)"/>'
               f'<rect x="522" y="556" width="36" height="60" rx="4" fill="{TURQ}"/>'
               f'<path d="M540,556 L540,616" stroke="{GOLD}" stroke-width="5"/>'
               f'<rect x="500" y="632" width="80" height="22" rx="4" fill="{BROWN}"/>')
    column = (f'<path d="M518,654 L562,654 L558,770 L522,770 Z" fill="url(#gold)"/>'
              f'<path d="M500,770 L580,770 L596,796 L484,796 Z" fill="url(#gold)"/>')
    return f'<path d="{canopy}" fill="url(#gold)"/>' + ribs + lantern + column


def icon():
    return svg(f'<rect width="{S}" height="{S}" fill="url(#bg)"/>' + ring(GOLD, 515, 5) + umbrella_icon()
               + word(IVORY, 150, 960))


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    files = {
        "var6_keychain_green": keychain("url(#bg)", "url(#gold)", GOLD),
        "var7_keychain_cream": keychain("url(#cream)", EMERALD, GOLD_DARK),
        "var8_photo_medina": photo(),
        "var9_rosette_below": rosette(),
        "var10_icon": icon(),
    }
    for name, s in files.items():
        (out / f"{name}.svg").write_text(s, encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
