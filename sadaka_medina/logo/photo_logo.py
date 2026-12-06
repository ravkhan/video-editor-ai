"""Final logo set built on variant 8 (real photo of the Prophet's Mosque umbrellas and minarets).

Usage: python photo_logo.py <out_dir> -> final_avatar, final_vertical, final_vertical_light, final_horizontal (.svg)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from textpath import text_path  # noqa: E402
from umbrella_logo import AMIRI, INTER_SB, RUQAA, divider  # noqa: E402
from umbrella_variants2 import DEFS, EMERALD, EMERALD_DEEP, GOLD, GOLD_DARK, GOLD_LIGHT, PHOTO, img, photo  # noqa: E402


def badge(cx, cy, r):
    """Round photo badge with a gold rim."""
    cid = f"c{cx}{cy}"
    return (f'<clipPath id="{cid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
            f'<g clip-path="url(#{cid})">{img(PHOTO, cx - r, cy - r, 2 * r, 2 * r)}</g>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#gold)" stroke-width="{r * 0.035:.1f}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 1.06:.1f}" fill="none" stroke="{GOLD}" stroke-width="2" stroke-opacity="0.7"/>')


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'{DEFS}{body}</svg>')


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "final_avatar.svg").write_text(photo(), encoding="utf-8")

    W, H = 1200, 1500
    word, _ = text_path(RUQAA, "صدقة", 210, 600, 1090)
    lat, _ = text_path(INTER_SB, "САДАКА В МЕДИНЕ", 46, 600, 1210, tracking=0.32)
    ar, _ = text_path(AMIRI, "المدينة المنورة", 44, 600, 1310)
    for name, bg, txt, sub in (("final_vertical", "url(#bg)", "url(#gold)", GOLD_LIGHT),
                               ("final_vertical_light", "url(#cream)", EMERALD, GOLD_DARK)):
        body = (f'<rect width="{W}" height="{H}" fill="{bg}"/>' + badge(600, 500, 330)
                + f'<path d="{word}" fill="{txt}"/><path d="{lat}" fill="{sub}"/>'
                + divider(600, 1252, 150, GOLD) + f'<path d="{ar}" fill="{sub}" fill-opacity="0.9"/>')
        (out / f"{name}.svg").write_text(svg(W, H, body), encoding="utf-8")

    W, H = 1800, 700
    word, _ = text_path(RUQAA, "صدقة", 230, 760, 400, anchor="start")
    lat, _ = text_path(INTER_SB, "САДАКА В МЕДИНЕ", 50, 768, 520, tracking=0.32, anchor="start")
    ar, _ = text_path(AMIRI, "المدينة المنورة", 46, 768, 610, anchor="start")
    body = (f'<rect width="{W}" height="{H}" fill="url(#bg)"/>' + badge(370, 350, 255)
            + f'<path d="M700,130 L700,590" stroke="{GOLD}" stroke-width="2" stroke-opacity="0.6"/>'
            + f'<path d="{word}" fill="url(#gold)"/><path d="{lat}" fill="{GOLD_LIGHT}"/>'
            + f'<path d="{ar}" fill="{GOLD_LIGHT}" fill-opacity="0.85"/>')
    (out / "final_horizontal.svg").write_text(svg(W, H, body), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
