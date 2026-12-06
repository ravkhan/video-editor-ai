"""Avatar concepts for the «Ваша Садака» (@vasha_sadaka) account. Usage: python vasha_logo.py <out_dir>"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from textpath import text_path  # noqa: E402
from umbrella_logo import INTER_SB, RUQAA, divider  # noqa: E402
from umbrella_variants2 import (EMERALD, EMERALD_DEEP, GOLD, GOLD_DARK, GOLD_LIGHT, PHOTO, S, img, umbrella_icon,  # noqa: E402
                                ring, svg)

INTER_XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
AR = "صدقتكم"


def t(font, s, size, y, fill, tracking=0, x=540):
    d, _ = text_path(font, s, size, x, y, tracking=tracking)
    return f'<path d="{d}" fill="{fill}"/>'


def photo_ar():
    """1: Medina photo, Arabic صدقتكم + ВАША САДАКА on the dark band."""
    return svg('<g clip-path="url(#circ)">' + img(PHOTO, 0, 0, S, S)
               + f'<rect width="{S}" height="{S}" fill="url(#shade)"/></g>' + ring(GOLD, 520, 10)
               + t(RUQAA, AR, 150, 900, "url(#gold)") + t(INTER_SB, "ВАША САДАКА", 40, 975, GOLD_LIGHT, 0.3))


def calligraphy():
    """2: big gold صدقتكم on emerald, ВАША САДАКА under a divider."""
    return svg(f'<rect width="{S}" height="{S}" fill="url(#bg)"/>' + ring(GOLD, 505, 6) + ring(GOLD, 480, 2)
               + t(RUQAA, AR, 270, 600, "url(#gold)") + divider(540, 690, 190, GOLD)
               + t(INTER_SB, "ВАША САДАКА", 54, 790, GOLD_LIGHT, 0.3))


def wordmark():
    """3: light, typographic — ВАША small, САДАКА big, gold umbrella on top."""
    return svg(f'<rect width="{S}" height="{S}" fill="url(#cream)"/>' + ring(GOLD_DARK, 505, 6)
               + f'<g transform="translate(540,300) scale(0.5) translate(-540,-490)">{umbrella_icon()}</g>'
               + t(INTER_SB, "ВАША", 64, 620, GOLD_DARK, 0.5) + t(INTER_XB, "САДАКА", 150, 780, EMERALD, 0.06)
               + t(RUQAA, AR, 90, 900, GOLD_DARK))


def photo_ru():
    """4: Medina photo with Cyrillic ВАША / САДАКА."""
    return svg('<g clip-path="url(#circ)">' + img(PHOTO, 0, 0, S, S)
               + f'<rect width="{S}" height="{S}" fill="url(#shade)"/></g>' + ring(GOLD, 520, 10)
               + t(INTER_SB, "ВАША", 46, 850, GOLD_LIGHT, 0.5) + t(INTER_XB, "САДАКА", 112, 960, "url(#gold)", 0.06))


def main(out):
    out = Path(out)
    for name, fn in (("vasha1_photo_arabic", photo_ar), ("vasha2_calligraphy", calligraphy),
                     ("vasha3_wordmark", wordmark), ("vasha4_photo_russian", photo_ru)):
        (out / f"{name}.svg").write_text(fn(), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
