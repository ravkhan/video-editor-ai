"""«Ваша садака» avatars based on the light calligraphy logo (avatar C): mosque replaced by an umbrella,
Russian tagline under the divider. Usage: python vasha_cream.py <out_dir>
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from textpath import text_path  # noqa: E402
from umbrella_logo import DEFS, GOLD, GOLD_DARK, GREEN, RUQAA, umbrella  # noqa: E402

INTER_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
INTER_MD = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
S = 1080
CREAM = "#F4EFE6"
TEXT = "#0B3D2C"

TAGLINES = {
    "t1": ("ВАША САДАКА", None),
    "t2": ("ВАША САДАКА", "В МЕДИНЕ И МЕККЕ"),
    "t3": ("ВАША САДАКА", "НА СВЯТЫХ ЗЕМЛЯХ"),
}


def umbrella_a():
    """Funnel umbrella with ribs, lantern and column (gold gradient), neck at (0,0)."""
    return f'<g transform="translate(540,300) scale(0.6)">{umbrella(rib_color=GOLD_DARK, window=GREEN)}</g>'


def umbrella_b():
    """Solid gold silhouette: wide canopy with scalloped rim, lantern, column."""
    top, edge, lx, rx, n = -150, 0, -175, 175, 4
    seg = (rx - lx) / n
    scal = "".join(f" Q{lx + seg * (k + 0.5):.1f},{top + 34} {lx + seg * (k + 1):.1f},{top}" for k in range(n))
    canopy = f"M-6,{edge} C-30,-60 -120,{top + 40} {lx},{top}{scal} C120,{top + 40} 30,-60 6,{edge} Z"
    ribs = "".join(f'<path d="M0,-4 Q{x * 0.4:.1f},{top + 70} {x:.1f},{top + 8}" stroke="{CREAM}" stroke-width="3.5" '
                   f'fill="none" stroke-linecap="round"/>' for x in (lx + seg, 0, rx - seg))
    lantern = (f'<path d="M-18,0 L18,0 L15,8 L-15,8 Z" fill="url(#gold)"/>'
               f'<rect x="-15" y="8" width="30" height="40" rx="3" fill="url(#gold)"/>'
               f'<rect x="-8" y="15" width="16" height="26" rx="2" fill="{GREEN}"/>')
    column = (f'<path d="M-10,48 L10,48 L9,112 L-9,112 Z" fill="url(#gold)"/>'
              f'<path d="M-20,112 L20,112 L27,124 L-27,124 Z" fill="url(#gold)"/>')
    return (f'<g transform="translate(540,300) scale(1.18)"><path d="{canopy}" fill="url(#canopy)"/>'
            + ribs + lantern + column + '</g>')


def avatar(umb, main, sub):
    word, _ = text_path(RUQAA, "صدقة", 290, 540, 690)
    has_sub = sub is not None
    dy = 738
    t1, _ = text_path(INTER_SB, main, 54 if not has_sub else 50, 540, 830 if not has_sub else 815, tracking=0.22)
    parts = [f'<rect width="{S}" height="{S}" fill="{CREAM}"/>',
             f'<circle cx="540" cy="540" r="500" fill="none" stroke="url(#gold)" stroke-width="10"/>',
             umb(), f'<path d="{word}" fill="{TEXT}"/>',
             f'<path d="M370,{dy} L510,{dy} M570,{dy} L710,{dy}" stroke="{GOLD}" stroke-width="4"/>',
             f'<path d="M540,{dy - 13} L553,{dy} L540,{dy + 13} L527,{dy} Z" fill="{GOLD}"/>',
             f'<path d="{t1}" fill="{TEXT}"/>']
    if has_sub:
        t2, _ = text_path(INTER_MD, sub, 36, 540, 873, tracking=0.2)
        parts.append(f'<path d="{t2}" fill="{GOLD_DARK}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}" width="{S}" height="{S}">'
            f'{DEFS}{"".join(parts)}</svg>')


def main(out):
    out = Path(out)
    for un, umb in (("a", umbrella_a), ("b", umbrella_b)):
        for tn, (m, s) in TAGLINES.items():
            (out / f"cream_{un}_{tn}.svg").write_text(avatar(umb, m, s), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
