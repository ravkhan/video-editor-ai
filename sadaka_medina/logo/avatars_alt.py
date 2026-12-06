"""Alternative Instagram avatar concepts for Садака Набави. Usage: python avatars_alt.py <out_dir>"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_logo import DEFS, GOLD, GOLD_LIGHT, GREEN, GREEN_DEEP, minaret, svg  # noqa: E402
from textpath import text_path  # noqa: E402

RUQAA = str(HERE / "fonts" / "ArefRuqaa.ttf")
AMIRI = str(HERE / "fonts" / "Amiri.ttf")
INTER_XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
S = 1080
CREAM = "#F4EFE6"


def mosque(fill, cut):
    """Dome, drum, finial, crescent and two minarets in emblem coords (centre x=300, y 130..400)."""
    return (f'<path d="M178,382 C176,300 228,248 300,206 C372,248 424,300 422,382 Z" fill="{fill}"/>'
            f'<path d="M166,382 L434,382 L434,400 L166,400 Z" fill="{fill}"/>'
            f'<path d="M297,206 L303,206 L303,168 L297,168 Z" fill="{fill}"/>'
            f'<circle cx="300" cy="150" r="17" fill="{fill}"/><circle cx="307" cy="145" r="14" fill="{cut}"/>'
            f'<path d="{minaret(112, 400, 196)}" fill="{fill}"/><path d="{minaret(488, 400, 196)}" fill="{fill}"/>')


def place(inner, cx, top, s):
    return f'<g transform="translate({cx - 300 * s},{top - 130 * s}) scale({s})">{inner}</g>'


def drop():
    """A: golden water drop with the mosque and صدقة cut in green."""
    d_drop = "M540,140 C610,270 830,420 830,640 A290,290 0 1 1 250,640 C250,420 470,270 540,140 Z"
    word, _ = text_path(RUQAA, "صدقة", 190, 540, 840)
    body = (f'<rect width="{S}" height="{S}" fill="url(#bg)"/>'
            f'<path d="{d_drop}" fill="url(#gold)"/>'
            + place(mosque(GREEN_DEEP, GOLD_LIGHT), 540, 400, 0.78)
            + f'<path d="M370,668 L710,668" stroke="{GREEN_DEEP}" stroke-width="5"/>'
            + f'<path d="{word}" fill="{GREEN_DEEP}"/>')
    return svg(S, S, body)


def badge():
    """B: round seal, Arabic المدينة المنورة along the top, SADAKA NABAWI along the bottom."""
    fonts = (f'<style>@font-face{{font-family:Amiri;src:url("file://{AMIRI}")}}'
             f'@font-face{{font-family:InterXB;src:url("file://{INTER_XB}")}}</style>')
    r_txt = 395
    top_arc = f"M{540 - r_txt},540 A{r_txt},{r_txt} 0 0 1 {540 + r_txt},540"
    bot_arc = f"M{540 - r_txt - 40},540 A{r_txt + 40},{r_txt + 40} 0 0 0 {540 + r_txt + 40},540"
    word, _ = text_path(RUQAA, "صدقة", 175, 540, 760)
    body = (fonts + f'<rect width="{S}" height="{S}" fill="url(#bg)"/>'
            f'<circle cx="540" cy="540" r="505" fill="none" stroke="url(#gold)" stroke-width="8"/>'
            f'<circle cx="540" cy="540" r="335" fill="none" stroke="url(#gold)" stroke-width="3"/>'
            f'<path id="ta" d="{top_arc}" fill="none"/><path id="ba" d="{bot_arc}" fill="none"/>'
            f'<text font-family="Amiri" font-weight="700" font-size="92" fill="{GOLD}" direction="rtl">'
            f'<textPath href="#ta" startOffset="50%" text-anchor="middle">المدينة المنورة</textPath></text>'
            f'<text font-family="InterXB" font-size="64" letter-spacing="14" fill="{GOLD_LIGHT}">'
            f'<textPath href="#ba" startOffset="50%" text-anchor="middle">SADAKA • NABAWI</textPath></text>'
            f'<path d="M115,540 L135,520 L155,540 L135,560 Z M925,540 L945,520 L965,540 L945,560 Z" fill="{GOLD}"/>'
            + place(mosque("url(#gold)", "#0F4734"), 540, 255, 0.82)
            + f'<path d="{word}" fill="url(#gold)"/>')
    return svg(S, S, body)


def calligraphy():
    """C: light, minimal — big green صدقة, small gold dome above, thin gold ring."""
    word, _ = text_path(RUQAA, "صدقة", 330, 540, 760)
    body = (f'<rect width="{S}" height="{S}" fill="{CREAM}"/>'
            f'<circle cx="540" cy="540" r="500" fill="none" stroke="url(#gold)" stroke-width="10"/>'
            + place(mosque("url(#gold)", CREAM), 540, 200, 0.62)
            + f'<path d="{word}" fill="{GREEN}"/>'
            + f'<path d="M380,850 L510,850 M570,850 L700,850" stroke="{GOLD}" stroke-width="4"/>'
            f'<path d="M540,836 L554,850 L540,864 L526,850 Z" fill="{GOLD}"/>')
    return svg(S, S, body)


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for name, fn in (("avatar_A_drop", drop), ("avatar_B_seal", badge), ("avatar_C_calligraphy", calligraphy)):
        (out / f"{name}.svg").write_text(fn(), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
