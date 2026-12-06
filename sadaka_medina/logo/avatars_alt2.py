"""More Instagram avatar concepts (D–G). Usage: python avatars_alt2.py <out_dir>"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_logo import GOLD, GOLD_LIGHT, GREEN, GREEN_DEEP, svg  # noqa: E402
from textpath import text_path  # noqa: E402

RUQAA = str(HERE / "fonts" / "ArefRuqaa.ttf")
KUFI = str(HERE / "fonts" / "ReemKufi.ttf")
INTER_XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
S = 1080
C = S / 2


def bg():
    return f'<rect width="{S}" height="{S}" fill="url(#bg)"/>'


def palm():
    """D: golden date palm with date clusters, صدقة below."""
    parts = [bg()]
    cx, crown_y, base_y = 540, 330, 760
    # gently curved trunk with ring marks
    parts.append(f'<path d="M520,{base_y} C528,620 548,470 532,{crown_y + 20} L552,{crown_y + 20} '
                 f'C570,470 552,620 562,{base_y} Z" fill="url(#gold)"/>')
    for k in range(9):
        y = crown_y + 50 + k * 45
        parts.append(f'<path d="M{528 + k * 0.5},{y} Q544,{y + 10} {558 - k * 0.3},{y}" stroke="{GREEN_DEEP}" '
                     f'stroke-width="4" fill="none" opacity="0.55"/>')
    # fronds
    for ang, length, droop in ((-168, 250, 60), (-140, 270, 40), (-112, 230, 10), (-90, 200, 0),
                               (-68, 230, 10), (-40, 270, 40), (-12, 250, 60), (-195, 200, 80), (15, 200, 80)):
        a = math.radians(ang)
        tx, ty = cx + length * math.cos(a), crown_y + length * math.sin(a) + droop
        mx, my = cx + length * 0.55 * math.cos(a), crown_y + length * 0.55 * math.sin(a) - 30
        nx, ny = -math.sin(a), math.cos(a)
        w = 34
        parts.append(f'<path d="M{cx},{crown_y} Q{mx + nx * w},{my + ny * w} {tx},{ty} '
                     f'Q{mx - nx * w * 0.4},{my - ny * w * 0.4} {cx},{crown_y} Z" fill="url(#gold)"/>')
    # date clusters
    for dx in (-38, 38):
        for i, (ox, oy) in enumerate(((0, 0), (-14, 18), (14, 18), (0, 36), (-22, 38), (22, 38), (-8, 56), (8, 56))):
            parts.append(f'<ellipse cx="{cx + dx + ox}" cy="{crown_y + 40 + oy}" rx="10" ry="13" fill="#8A5A1E"/>')
    parts.append(f'<path d="M380,{base_y + 4} Q540,{base_y - 26} 700,{base_y + 4}" stroke="url(#gold)" stroke-width="6" fill="none"/>')
    word, _ = text_path(RUQAA, "صدقة", 170, 540, 925)
    parts.append(f'<path d="{word}" fill="url(#gold)"/>')
    return svg(S, S, "".join(parts))


def star_pts(r_out, cx=C, cy=C):
    r_in = r_out * math.cos(math.pi / 4) / math.cos(math.pi / 8)
    pts = []
    for k in range(16):
        r = r_out if k % 2 == 0 else r_in
        a = math.radians(k * 22.5 - 90)
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return "M" + " L".join(pts) + " Z"


def star():
    """E: eight-pointed Islamic star (Rub el Hizb) with Kufic صدقة."""
    word, _ = text_path(KUFI, "صدقة", 210, 540, 600)
    sub, _ = text_path(INTER_XB, "NABAWI", 46, 540, 700, tracking=0.35)
    body = (bg() + f'<path d="{star_pts(470)}" fill="url(#gold)"/>'
            f'<path d="{star_pts(440)}" fill="{GREEN_DEEP}"/>'
            f'<path d="{star_pts(405)}" fill="none" stroke="url(#gold)" stroke-width="3"/>'
            f'<circle cx="540" cy="335" r="22" fill="{GOLD_LIGHT}"/><circle cx="550" cy="328" r="18" fill="{GREEN_DEEP}"/>'
            f'<path d="{word}" fill="url(#gold)"/><path d="{sub}" fill="{GOLD_LIGHT}"/>')
    return svg(S, S, body)


def umbrella():
    """F: the famous umbrellas of the Prophet's Mosque, with a lantern, صدقة below."""
    top, tip_y, lx, rx = 250, 455, 200, 880
    n = 6
    scallops = ""
    seg = (rx - lx) / n
    for k in range(n):
        x0 = lx + k * seg
        scallops += f" Q{x0 + seg / 2},{tip_y - 52} {x0 + seg},{tip_y}"
    canopy = (f"M540,{top} C536,{top + 160} 390,{tip_y - 8} {lx},{tip_y - 34} L{lx},{tip_y}{scallops} "
              f"L{rx},{tip_y - 34} C690,{tip_y - 8} 544,{top + 160} 540,{top} Z")
    ribs = "".join(f'<path d="M540,{top + 8} Q{540 + (x - 540) * 0.5},{tip_y - 120} {x},{tip_y - 30}" '
                   f'stroke="{GREEN_DEEP}" stroke-width="3" fill="none" opacity="0.4"/>'
                   for x in (lx + seg, lx + 2 * seg, 540, rx - 2 * seg, rx - seg))
    pole = f'<path d="M528,{tip_y - 40} L552,{tip_y - 40} L556,780 L524,780 Z" fill="url(#gold)"/>'
    lantern = (f'<path d="M512,470 L568,470 L578,500 L568,560 L512,560 L502,500 Z" fill="{GOLD_LIGHT}"/>'
               f'<path d="M524,485 L556,485 L560,545 L520,545 Z" fill="{GREEN_DEEP}" opacity="0.55"/>'
               f'<path d="M506,560 L574,560 L566,578 L514,578 Z" fill="url(#gold)"/>')
    base = f'<path d="M470,780 L610,780 L624,800 L456,800 Z" fill="url(#gold)"/>'
    word, _ = text_path(RUQAA, "صدقة", 165, 540, 945)
    body = (bg() + f'<path d="{canopy}" fill="url(#gold)" fill-rule="nonzero"/>' + ribs + pole + lantern + base
            + f'<path d="{word}" fill="url(#gold)"/>')
    return svg(S, S, body)


def gold_kufi():
    """G: inverted — gold background, dark-green Kufic صدقة and SADAKA NABAWI."""
    word, _ = text_path(KUFI, "صدقة", 300, 540, 610)
    sub, _ = text_path(INTER_XB, "SADAKA NABAWI", 54, 540, 760, tracking=0.22)
    body = (f'<rect width="{S}" height="{S}" fill="url(#gold)"/>'
            f'<circle cx="540" cy="540" r="490" fill="none" stroke="{GREEN_DEEP}" stroke-width="6"/>'
            f'<path d="{word}" fill="{GREEN_DEEP}"/>'
            f'<path d="M330,680 L510,680 M570,680 L750,680" stroke="{GREEN_DEEP}" stroke-width="4"/>'
            f'<path d="M540,666 L554,680 L540,694 L526,680 Z" fill="{GREEN_DEEP}"/>'
            f'<path d="{sub}" fill="{GREEN_DEEP}"/>')
    return svg(S, S, body)


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for name, fn in (("avatar_D_palm", palm), ("avatar_E_star", star),
                     ("avatar_F_umbrella", umbrella), ("avatar_G_gold_kufi", gold_kufi)):
        (out / f"{name}.svg").write_text(fn(), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
