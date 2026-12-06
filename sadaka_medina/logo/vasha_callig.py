"""«Ваша Садака» calligraphy avatars: صدقتكم in several Arabic faces, crisp solid fills.

Usage: python vasha_callig.py <out_dir>
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from textpath import text_bbox, text_path  # noqa: E402
from umbrella_logo import INTER_SB, divider  # noqa: E402
from umbrella_variants2 import EMERALD, EMERALD_DEEP, GOLD, GOLD_DARK, GOLD_LIGHT, S, ring, svg  # noqa: E402

F = HERE / "fonts"
AR = "صدقتكم"
INTER_XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"

# (name, font, target width of the Arabic word, background, word colour, sub colour)
VARIANTS = [
    ("c1_ruqaa", "ArefRuqaa.ttf", "url(#bg)", GOLD, GOLD_LIGHT),
    ("c2_nastaliq", "NotoNastaliqUrdu.ttf", "url(#bg)", GOLD, GOLD_LIGHT),
    ("c3_kufi", "NotoKufiArabic.ttf", EMERALD_DEEP, GOLD, GOLD_LIGHT),
    ("c4_messiri", "ElMessiri.ttf", "url(#cream)", EMERALD, GOLD_DARK),
    ("c5_rakkas", "Rakkas.ttf", "url(#bg)", GOLD, GOLD_LIGHT),
    ("c6_amiri", "Amiri.ttf", "url(#cream)", EMERALD, GOLD_DARK),
    ("c7_lalezar", "Lalezar.ttf", EMERALD_DEEP, GOLD, GOLD_LIGHT),
    ("c8_marhey", "Marhey.ttf", "url(#cream)", EMERALD, GOLD_DARK),
]


def word_fit(font, target_w=700, cy=500):
    """Size the word so that its ink is target_w wide, centred on (540, cy)."""
    w, _, _ = text_bbox(str(font), AR, 100)
    size = min(100 * target_w / w, 330)
    w, asc, desc = text_bbox(str(font), AR, size)
    base = min(cy + (asc - desc) / 2, 655 - desc)  # keep long descenders clear of the divider
    d, _ = text_path(str(font), AR, size, 540, base)
    return d


def avatar(font, bg, fill, sub):
    d = word_fit(F / font, 560 if "Nastaliq" in font else 700)
    light = bg == "url(#cream)"
    shadow = "#000" if not light else "#7A5A1E"
    lat, _ = text_path(INTER_SB, "ВАША САДАКА", 60, 540, 815, tracking=0.28)
    body = (f'<rect width="{S}" height="{S}" fill="{bg}"/>'
            + ring(GOLD if not light else GOLD_DARK, 505, 6) + ring(GOLD if not light else GOLD_DARK, 482, 2)
            + f'<path d="{d}" fill="{shadow}" fill-opacity="0.28" transform="translate(0,8)"/>'
            + f'<path d="{d}" fill="{fill}" stroke="{fill}" stroke-width="1.5" stroke-linejoin="round"/>'
            + divider(540, 712, 200, GOLD if not light else GOLD_DARK)
            + f'<path d="{lat}" fill="{sub}"/>')
    return svg(body)


def main(out):
    out = Path(out)
    for name, font, bg, fill, sub in VARIANTS:
        (out / f"{name}.svg").write_text(avatar(font, bg, fill, sub), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
