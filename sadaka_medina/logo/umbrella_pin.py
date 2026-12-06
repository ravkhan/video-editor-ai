"""Umbrella logo in the style of the enamel keychain (Prophet's Mosque umbrella seen from below).

Same layouts as umbrella_logo.py, only the umbrella drawing changes.
Usage: python umbrella_pin.py <out_dir>  -> pin_avatar.svg, pin_vertical.svg, pin_vertical_light.svg, pin_horizontal.svg
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from textpath import text_path  # noqa: E402
from umbrella_logo import (AMIRI, CREAM, GOLD, GOLD_DARK, GOLD_LIGHT, GREEN, GREEN_DEEP,  # noqa: E402
                           INTER_SB, RUQAA, divider)

IVORY = "#F6EED8"
BLUE = "#5C9FD8"
BROWN = "#6E4124"
LINE = "#7A5A1E"  # cloisonné line colour

DEFS = f"""<defs>
  <radialGradient id="bg" cx="0.5" cy="0.38" r="0.75">
    <stop offset="0" stop-color="#114A38"/><stop offset="1" stop-color="{GREEN_DEEP}"/>
  </radialGradient>
  <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{GOLD_LIGHT}"/><stop offset="1" stop-color="{GOLD}"/>
  </linearGradient>
  <linearGradient id="metal" gradientUnits="userSpaceOnUse" x1="-60" y1="0" x2="60" y2="0">
    <stop offset="0" stop-color="{GOLD_DARK}"/><stop offset="0.45" stop-color="{GOLD_LIGHT}"/>
    <stop offset="1" stop-color="{GOLD_DARK}"/>
  </linearGradient>
  <linearGradient id="col" gradientUnits="userSpaceOnUse" x1="-40" y1="0" x2="40" y2="0">
    <stop offset="0" stop-color="#C99A2E"/><stop offset="0.5" stop-color="#F2D36B"/>
    <stop offset="1" stop-color="#C99A2E"/>
  </linearGradient>
</defs>"""


def wavy(points, amp=9, per=30):
    """Polyline -> path with small scallops along every edge (the canopy's fringe)."""
    d = f"M{points[0][0]:.1f},{points[0][1]:.1f}"
    for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / per))
        nx, ny = (y1 - y0) / L, -(x1 - x0) / L  # outward normal for clockwise polygon
        for k in range(n):
            ax, ay = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
            bx, by = x0 + (x1 - x0) * (k + 1) / n, y0 + (y1 - y0) * (k + 1) / n
            mx, my = (ax + bx) / 2 + nx * amp, (ay + by) / 2 + ny * amp
            d += f" Q{mx:.1f},{my:.1f} {bx:.1f},{by:.1f}"
    return d + " Z"


# canopy outline (clockwise), neck of the umbrella at (0,0)
CANOPY = [(-290, -265), (290, -265), (400, -150), (225, -6), (-225, -6), (-400, -150)]


def scaled(pts, s, cy=-135):
    return [(x * s, cy + (y - cy) * s) for x, y in pts]


def ornament():
    """Fan under the canopy: zigzag ring with dots, gold petals radiating from the column top."""
    parts = []
    cx, cy = 0, -14
    r_in, r_out = 132, 188
    n = 11
    zig = []
    for k in range(2 * n + 1):
        a = math.pi + math.pi * k / (2 * n)
        r = r_out if k % 2 else r_in
        zig.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in zig)
    parts.append(f'<path d="{d}" fill="#FFFFFF" stroke="{LINE}" stroke-width="2.2" stroke-linejoin="round"/>')
    for k in range(n):
        a = math.pi + math.pi * (2 * k + 1) / (2 * n)
        x, y = cx + (r_in + 22) * math.cos(a), cy + (r_in + 22) * math.sin(a)
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.2" fill="{LINE}"/>')
    # gold petals
    for k in range(9):
        a = math.pi + math.pi * (k + 0.5) / 9
        tip = (cx + 126 * math.cos(a), cy + 126 * math.sin(a))
        w = 0.2
        l1 = (cx + 72 * math.cos(a - w), cy + 72 * math.sin(a - w))
        l2 = (cx + 72 * math.cos(a + w), cy + 72 * math.sin(a + w))
        parts.append(f'<path d="M{cx},{cy} Q{l1[0]:.1f},{l1[1]:.1f} {tip[0]:.1f},{tip[1]:.1f} '
                     f'Q{l2[0]:.1f},{l2[1]:.1f} {cx},{cy} Z" fill="url(#col)" stroke="{LINE}" stroke-width="1.6"/>')
        # diamond leaf at the tip
        dx, dy = math.cos(a), math.sin(a)
        px, py = -dy, dx
        c = (tip[0] - dx * 6, tip[1] - dy * 6)
        parts.append(f'<path d="M{c[0] + dx * 16:.1f},{c[1] + dy * 16:.1f} L{c[0] + px * 8:.1f},{c[1] + py * 8:.1f} '
                     f'L{c[0] - dx * 6:.1f},{c[1] - dy * 6:.1f} L{c[0] - px * 8:.1f},{c[1] - py * 8:.1f} Z" '
                     f'fill="url(#col)" stroke="{LINE}" stroke-width="1.4"/>')
    return "".join(parts)


def umbrella():
    canopy = wavy(CANOPY)
    rims = "".join(f'<path d="{wavy(scaled(CANOPY, s), amp=6 * s)}" fill="none" stroke="{GOLD_DARK}" stroke-width="2.2"/>'
                   for s in (0.955, 0.915, 0.875))
    lantern = (
        f'<path d="M-50,-6 L50,-6 L45,8 L-45,8 Z" fill="url(#metal)" stroke="{LINE}" stroke-width="1.6"/>'
        f'<path d="M-44,8 L44,8 L44,92 L-44,92 Z" fill="url(#metal)" stroke="{LINE}" stroke-width="1.6"/>'
        f'<path d="M-36,18 L-24,18 L-24,82 L-36,82 Z M24,18 L36,18 L36,82 L24,82 Z" fill="{BLUE}" stroke="{LINE}" stroke-width="1.6"/>'
        f'<path d="M-14,18 L14,18 L14,82 L-14,82 Z" fill="{BLUE}" stroke="{LINE}" stroke-width="1.6"/>'
        f'<path d="M-46,92 L46,92 L46,118 L-46,118 Z" fill="{BROWN}" stroke="{LINE}" stroke-width="1.6"/>'
        f'<path d="M-34,99 L34,99 L34,111 L-34,111 Z" fill="none" stroke="#A8744A" stroke-width="1.4"/>'
    )
    panels = "".join(f'<path d="M-24,{y} L24,{y}" stroke="{LINE}" stroke-width="1.5"/>' for y in (170, 222))
    column = (
        f'<path d="M-36,118 L36,118 L32,268 L-32,268 Z" fill="url(#col)" stroke="{LINE}" stroke-width="1.6"/>'
        f'<path d="M-24,126 L24,126 L22,262 L-22,262 Z" fill="none" stroke="{LINE}" stroke-width="1.5"/>' + panels +
        f'<path d="M-34,268 L34,268 L54,292 L54,308 L-54,308 L-54,292 Z" fill="url(#col)" stroke="{LINE}" stroke-width="1.6"/>'
        f'<path d="M-46,292 L46,292" stroke="{LINE}" stroke-width="1.5"/>'
    )
    return (f'<path d="{canopy}" fill="url(#metal)" transform="translate(0,5)" opacity="0.9"/>'  # metal edge/shadow
            f'<path d="{canopy}" fill="{IVORY}" stroke="{GOLD}" stroke-width="7" stroke-linejoin="round"/>'
            + rims + ornament() + lantern + column)


def place(cx, neck_y, s):
    return f'<g transform="translate({cx},{neck_y}) scale({s})">{umbrella()}</g>'


def svg(w, h, body, bg=None):
    r = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f"{DEFS}{r}{body}</svg>")


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)

    S = 1080
    word, _ = text_path(RUQAA, "صدقة", 165, 540, 935)
    body = (f'<rect width="{S}" height="{S}" fill="url(#bg)"/>'
            f'<circle cx="540" cy="540" r="512" fill="none" stroke="{GOLD}" stroke-width="3" stroke-opacity="0.8"/>'
            + place(540, 470, 0.95) + f'<path d="{word}" fill="url(#gold)"/>')
    (out / "pin_avatar.svg").write_text(svg(S, S, body), encoding="utf-8")

    W, H = 1200, 1500
    word, _ = text_path(RUQAA, "صدقة", 210, 600, 1080)
    lat, _ = text_path(INTER_SB, "САДАКА В МЕДИНЕ", 46, 600, 1200, tracking=0.32)
    ar, _ = text_path(AMIRI, "المدينة المنورة", 44, 600, 1300)
    for name, bgc, txt, sub in (("pin_vertical", GREEN_DEEP, "url(#gold)", GOLD_LIGHT),
                                ("pin_vertical_light", CREAM, GREEN, GOLD_DARK)):
        bg_el = '<rect width="1200" height="1500" fill="url(#bg)"/>' if bgc == GREEN_DEEP else ""
        body = (bg_el + place(600, 500, 1.12)
                + f'<path d="{word}" fill="{txt}"/>' + f'<path d="{lat}" fill="{sub}"/>'
                + divider(600, 1242, 150, GOLD) + f'<path d="{ar}" fill="{sub}" fill-opacity="0.9"/>')
        (out / f"{name}.svg").write_text(svg(W, H, body, bg=bgc), encoding="utf-8")

    W, H = 1800, 700
    word, _ = text_path(RUQAA, "صدقة", 230, 800, 400, anchor="start")
    lat, _ = text_path(INTER_SB, "САДАКА В МЕДИНЕ", 50, 808, 520, tracking=0.32, anchor="start")
    ar, _ = text_path(AMIRI, "المدينة المنورة", 46, 808, 610, anchor="start")
    body = ('<rect width="1800" height="700" fill="url(#bg)"/>' + place(390, 340, 0.86)
            + f'<path d="M760,130 L760,590" stroke="{GOLD}" stroke-width="2" stroke-opacity="0.6"/>'
            + f'<path d="{word}" fill="url(#gold)"/><path d="{lat}" fill="{GOLD_LIGHT}"/>'
            + f'<path d="{ar}" fill="{GOLD_LIGHT}" fill-opacity="0.85"/>')
    (out / "pin_horizontal.svg").write_text(svg(W, H, body, bg=GREEN_DEEP), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
