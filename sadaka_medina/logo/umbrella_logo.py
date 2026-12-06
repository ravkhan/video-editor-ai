"""«Садака Набави» logo built around the umbrellas of the Prophet's Mosque ﷺ.

Usage: python umbrella_logo.py <out_dir>
Outputs: umbrella_avatar.svg, umbrella_vertical.svg, umbrella_horizontal.svg, umbrella_vertical_light.svg
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from textpath import text_path  # noqa: E402

RUQAA = str(HERE / "fonts" / "ArefRuqaa.ttf")
AMIRI = str(HERE / "fonts" / "Amiri.ttf")
INTER_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
INTER_MD = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"

GREEN = "#0C3A2C"
GREEN_DEEP = "#082A20"
GOLD = "#D9B064"
GOLD_LIGHT = "#F3DDA6"
GOLD_DARK = "#A97C34"
CREAM = "#F5F0E6"

DEFS = f"""<defs>
  <radialGradient id="bg" cx="0.5" cy="0.38" r="0.75">
    <stop offset="0" stop-color="#114A38"/><stop offset="1" stop-color="{GREEN_DEEP}"/>
  </radialGradient>
  <linearGradient id="canopy" gradientUnits="userSpaceOnUse" x1="0" y1="-215" x2="0" y2="0">
    <stop offset="0" stop-color="{GOLD_LIGHT}"/><stop offset="0.6" stop-color="{GOLD}"/>
    <stop offset="1" stop-color="{GOLD_DARK}"/>
  </linearGradient>
  <linearGradient id="metal" gradientUnits="userSpaceOnUse" x1="-30" y1="0" x2="30" y2="0">
    <stop offset="0" stop-color="{GOLD_DARK}"/><stop offset="0.45" stop-color="{GOLD_LIGHT}"/>
    <stop offset="1" stop-color="{GOLD_DARK}"/>
  </linearGradient>
  <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{GOLD_LIGHT}"/><stop offset="1" stop-color="{GOLD}"/>
  </linearGradient>
</defs>"""

TIPS = [-350 + 87.5 * k for k in range(9)]   # rib tips along the top edge
TOP = -210


def umbrella(rib_color=GREEN_DEEP, window=GREEN_DEEP):
    """Umbrella in local coords: neck at (0,0), canopy up to y=-210, column down to y=320."""
    scallops = "".join(f" Q{(a + b) / 2},{TOP + 30} {b},{TOP}" for a, b in zip(TIPS, TIPS[1:]))
    canopy = (f"M-13,0 C-40,-78 -175,-128 {TIPS[0]},{TOP + 4} L{TIPS[0] + 6},{TOP}{scallops} "
              f"L{TIPS[-1]},{TOP + 4} C175,-128 40,-78 13,0 Z")
    ribs = "".join(
        f'<path d="M0,-6 C{x * 0.08:.1f},-95 {x * 0.55:.1f},-170 {x:.1f},{TOP + 2}" '
        f'stroke="{rib_color}" stroke-width="2.4" fill="none" stroke-opacity="0.32"/>'
        for x in TIPS[1:-1])
    lantern = (
        f'<path d="M-24,4 L24,4 L19,14 L-19,14 Z" fill="url(#metal)"/>'
        f'<path d="M-22,14 L22,14 L22,84 Q0,96 -22,84 Z" fill="url(#metal)"/>'
        f'<path d="M-12,24 L12,24 L12,74 Q0,80 -12,74 Z" fill="{window}" fill-opacity="0.75"/>'
        f'<path d="M0,24 L0,76" stroke="url(#metal)" stroke-width="3"/>'
    )
    column = (
        f'<path d="M-25,96 L25,96 L22,110 L-22,110 Z" fill="url(#metal)"/>'
        f'<path d="M-15,110 L15,110 L17,300 L-17,300 Z" fill="url(#metal)"/>'
        f'<path d="M-27,250 L27,250 L33,272 L-33,272 Z" fill="url(#metal)"/>'
    )
    return f'<path d="{canopy}" fill="url(#canopy)"/>{ribs}{lantern}{column}'


def place(cx, neck_y, s, **kw):
    return f'<g transform="translate({cx},{neck_y}) scale({s})">{umbrella(**kw)}</g>'


def svg(w, h, body, bg=None):
    r = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f"{DEFS}{r}{body}</svg>")


def divider(cx, y, half, color):
    return (f'<path d="M{cx - half},{y} L{cx - 16},{y} M{cx + 16},{y} L{cx + half},{y}" stroke="{color}" stroke-width="2"/>'
            f'<path d="M{cx},{y - 7} L{cx + 7},{y} L{cx},{y + 7} L{cx - 7},{y} Z" fill="{color}"/>')


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)

    # Avatar 1080: full-bleed (Instagram crops to a circle)
    S = 1080
    word, _ = text_path(RUQAA, "صدقة", 185, 540, 900)
    body = (f'<rect width="{S}" height="{S}" fill="url(#bg)"/>'
            f'<circle cx="540" cy="540" r="512" fill="none" stroke="{GOLD}" stroke-width="3" stroke-opacity="0.8"/>'
            + place(540, 470, 0.9)
            + f'<path d="{word}" fill="url(#gold)"/>')
    (out / "umbrella_avatar.svg").write_text(svg(S, S, body), encoding="utf-8")

    # Vertical lockup 1200x1500
    W, H = 1200, 1500
    word, _ = text_path(RUQAA, "صدقة", 210, 600, 1060)
    lat, _ = text_path(INTER_SB, "SADAKA AL-MADINA", 46, 600, 1190, tracking=0.32)
    ar, _ = text_path(AMIRI, "المدينة المنورة", 44, 600, 1290)
    for name, bgc, txt, sub in (("umbrella_vertical", GREEN_DEEP, "url(#gold)", GOLD_LIGHT),
                                ("umbrella_vertical_light", CREAM, GREEN, GOLD_DARK)):
        bg_el = '<rect width="1200" height="1500" fill="url(#bg)"/>' if bgc == GREEN_DEEP else ""
        body = (bg_el + place(600, 520, 1.15, window=GREEN_DEEP)
                + f'<path d="{word}" fill="{txt}"/>' + f'<path d="{lat}" fill="{sub}"/>'
                + divider(600, 1232, 150, GOLD)
                + f'<path d="{ar}" fill="{sub}" fill-opacity="0.9"/>')
        (out / f"{name}.svg").write_text(svg(W, H, body, bg=bgc), encoding="utf-8")

    # Horizontal lockup 1800x700
    W, H = 1800, 700
    word, _ = text_path(RUQAA, "صدقة", 230, 760, 400, anchor="start")
    # right-to-left word anchored by its left edge for the lockup
    lat, _ = text_path(INTER_SB, "SADAKA AL-MADINA", 50, 768, 520, tracking=0.32, anchor="start")
    ar, _ = text_path(AMIRI, "المدينة المنورة", 46, 768, 610, anchor="start")
    body = ('<rect width="1800" height="700" fill="url(#bg)"/>'
            + place(375, 370, 0.86)
            + f'<path d="M720,130 L720,590" stroke="{GOLD}" stroke-width="2" stroke-opacity="0.6"/>'
            + f'<path d="{word}" fill="url(#gold)"/><path d="{lat}" fill="{GOLD_LIGHT}"/>'
            + f'<path d="{ar}" fill="{GOLD_LIGHT}" fill-opacity="0.85"/>')
    (out / "umbrella_horizontal.svg").write_text(svg(W, H, body, bg=GREEN_DEEP), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
