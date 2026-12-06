"""Generate the «Садака в Медине» logo set as SVG (all text converted to outlines).

Usage: python make_logo.py <out_dir>
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from textpath import text_path  # noqa: E402

ARABIC = str(HERE / "fonts" / "ArefRuqaa.ttf")
INTER_XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
INTER_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"

GREEN = "#0C3A2C"
GREEN_DEEP = "#082A20"
GOLD = "#E2BA62"
GOLD_LIGHT = "#F5D68C"
GOLD_DARK = "#B8893A"
WHITE = "#FFFFFF"

DEFS = f"""
<defs>
  <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{GOLD_LIGHT}"/>
    <stop offset="0.55" stop-color="{GOLD}"/>
    <stop offset="1" stop-color="{GOLD_DARK}"/>
  </linearGradient>
  <linearGradient id="goldH" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{GOLD_DARK}"/>
    <stop offset="0.5" stop-color="{GOLD_LIGHT}"/>
    <stop offset="1" stop-color="{GOLD_DARK}"/>
  </linearGradient>
  <radialGradient id="bg" cx="0.5" cy="0.35" r="0.8">
    <stop offset="0" stop-color="#11503C"/>
    <stop offset="1" stop-color="{GREEN_DEEP}"/>
  </radialGradient>
</defs>"""


def arch_path(x, y, w, h, shoulder):
    """Pointed (Islamic) arch: base at y+h, springing at y+shoulder, apex at (x+w/2, y)."""
    cx = x + w / 2
    sy = y + shoulder
    return (f"M{x},{y + h} L{x},{sy} C{x},{sy - shoulder * 0.55} {cx - w * 0.2},{y + shoulder * 0.22} {cx},{y} "
            f"C{cx + w * 0.2},{y + shoulder * 0.22} {x + w},{sy - shoulder * 0.55} {x + w},{sy} L{x + w},{y + h} Z")


def minaret(cx, base, top, w=20):
    """Slender minaret: shaft, two balconies, pointed cap with small finial."""
    hw = w / 2
    shaft = f"M{cx - hw},{base} L{cx - hw},{top} L{cx + hw},{top} L{cx + hw},{base} Z"
    b1 = base - (base - top) * 0.45
    b2 = top + 4
    balconies = "".join(
        f"M{cx - hw - 7},{b} L{cx + hw + 7},{b} L{cx + hw + 4},{b + 9} L{cx - hw - 4},{b + 9} Z" for b in (b1, b2))
    cap = f"M{cx - hw - 2},{top} Q{cx - hw},{top - 26} {cx},{top - 46} Q{cx + hw},{top - 26} {cx + hw + 2},{top} Z"
    fin = f"M{cx - 1.6},{top - 46} L{cx + 1.6},{top - 46} L{cx + 1.6},{top - 64} L{cx - 1.6},{top - 64} Z"
    return shaft + balconies + cap + fin


def crescent(cx, cy, r):
    # outer circle minus offset circle, as an evenodd-free path using two arcs
    return (f"M{cx},{cy - r} A{r},{r} 0 1 0 {cx},{cy + r} "
            f"A{r * 0.78},{r * 0.78} 0 1 1 {cx},{cy - r} Z")


def emblem(ox, oy, s=1.0, on_dark=True):
    """Arch emblem, 600 x 780 units, placed at (ox, oy) with scale s."""
    fill_inner = "url(#bg)" if on_dark else GREEN
    parts = []
    parts.append(f'<path d="{arch_path(0, 0, 600, 780, 300)}" fill="{fill_inner}"/>')
    parts.append(f'<path d="{arch_path(0, 0, 600, 780, 300)}" fill="none" stroke="url(#gold)" stroke-width="10"/>')
    parts.append(f'<path d="{arch_path(24, 30, 552, 726, 282)}" fill="none" stroke="url(#gold)" stroke-width="3" opacity="0.9"/>')
    # mosque silhouette
    dome = ("M178,382 C176,300 228,248 300,206 C372,248 424,300 422,382 Z")
    drum = "M166,382 L434,382 L434,400 L166,400 Z"
    finial = "M297,206 L303,206 L303,168 L297,168 Z"
    parts.append(f'<path d="{dome}" fill="url(#gold)"/>')
    # subtle ribs on dome
    parts.append('<path d="M300,212 C268,250 254,310 256,380 M300,212 C332,250 346,310 344,380 M300,212 L300,380" '
                 f'fill="none" stroke="{GREEN}" stroke-width="3" opacity="0.35"/>')
    parts.append(f'<path d="{drum}" fill="url(#gold)"/>')
    parts.append(f'<path d="{finial}" fill="url(#gold)"/>')
    parts.append(f'<circle cx="300" cy="150" r="17" fill="{GOLD_LIGHT}"/>')
    parts.append('<circle cx="307" cy="145" r="14" fill="#0F4734"/>')
    parts.append(f'<path d="{minaret(112, 400, 196)}" fill="url(#gold)"/>')
    parts.append(f'<path d="{minaret(488, 400, 196)}" fill="url(#gold)"/>')
    # base line with diamond
    parts.append('<path d="M70,416 L262,416 M338,416 L530,416" stroke="url(#goldH)" stroke-width="4"/>')
    parts.append(f'<path d="M300,402 L314,416 L300,430 L286,416 Z" fill="{GOLD}"/>')
    # calligraphy
    d, w = text_path(ARABIC, "صدقة", 230, 300, 655)
    parts.append(f'<path d="{d}" fill="url(#gold)"/>')
    # bottom ornament
    parts.append('<path d="M190,725 L282,725 M318,725 L410,725" stroke="url(#goldH)" stroke-width="3"/>')
    parts.append(f'<path d="M300,715 L310,725 L300,735 L290,725 Z" fill="{GOLD}"/>')
    return f'<g transform="translate({ox},{oy}) scale({s})">{"".join(parts)}</g>'


def wordmark(cx, top, size=1.0, dark_bg=True, align="middle"):
    main = WHITE if dark_bg else GREEN
    d1, w1 = text_path(INTER_XB, "САДАКА", 128 * size, cx, top + 120 * size, tracking=0.06, anchor=align)
    d2, w2 = text_path(INTER_XB, "В МЕДИНЕ", 92 * size, cx, top + 232 * size, tracking=0.12, anchor=align)
    return (f'<path d="{d1}" fill="{main}"/><path d="{d2}" fill="url(#gold)"/>'), max(w1, w2)


def svg(w, h, body, bg=None):
    bgrect = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f"{DEFS}{bgrect}{body}</svg>")


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)

    # 1. Vertical lockup on dark green
    W, H = 1200, 1500
    wm, _ = wordmark(W / 2, 1030)
    tag_d, _ = text_path(INTER_SB, "у Мечети Пророка", 34, W / 2, 1345, tracking=0.08)
    body = emblem(300, 190) + wm + f'<path d="{tag_d}" fill="{GOLD_LIGHT}" opacity="0.85"/>'
    (out / "logo_vertical_green.svg").write_text(svg(W, H, body, bg=GREEN_DEEP), encoding="utf-8")

    # 2. Vertical lockup, transparent, for light backgrounds
    wm_l, _ = wordmark(W / 2, 1030, dark_bg=False)
    body = emblem(300, 190, on_dark=False) + wm_l + f'<path d="{tag_d}" fill="{GOLD_DARK}"/>'
    (out / "logo_vertical_light.svg").write_text(svg(W, H, body), encoding="utf-8")

    # 3. Icon / avatar (round, for Instagram/WhatsApp/Telegram)
    S = 1080
    body = (f'<circle cx="{S / 2}" cy="{S / 2}" r="{S / 2}" fill="url(#bg)"/>'
            f'<circle cx="{S / 2}" cy="{S / 2}" r="{S / 2 - 22}" fill="none" stroke="url(#gold)" stroke-width="6"/>'
            + emblem(S / 2 - 300 * 0.98, 150, 0.98))
    (out / "logo_icon.svg").write_text(svg(S, S, body), encoding="utf-8")

    # 3b. Instagram avatar: full-bleed square (Instagram crops to a circle), emblem enlarged for small sizes
    body = (f'<rect width="{S}" height="{S}" fill="url(#bg)"/>'
            f'<circle cx="{S / 2}" cy="{S / 2}" r="{S / 2 - 26}" fill="none" stroke="url(#gold)" stroke-width="7"/>'
            + emblem(S / 2 - 300 * 0.97, 162, 0.97))
    (out / "logo_avatar.svg").write_text(svg(S, S, body, bg=GREEN_DEEP), encoding="utf-8")

    # 4. Horizontal lockup (website header, video watermark, banners)
    W, H = 1800, 700
    s = 0.72
    wm_h, _ = wordmark(700, 150, size=1.45, align="start")
    tag_h, _ = text_path(INTER_SB, "у Мечети Пророка", 44, 702, 560, tracking=0.08, anchor="start")
    body = (emblem(110, 70, s) + wm_h
            + f'<path d="{tag_h}" fill="{GOLD_LIGHT}" opacity="0.9"/>')
    (out / "logo_horizontal_green.svg").write_text(svg(W, H, body, bg=GREEN_DEEP), encoding="utf-8")

    # 5. Variants with the Instagram handle
    handle = "@sadaka.nabawi"
    W, H = 1200, 1500
    hd, _ = text_path(INTER_SB, handle, 46, W / 2, 1420, tracking=0.04)
    tag_v, _ = text_path(INTER_SB, "у Мечети Пророка", 34, W / 2, 1300, tracking=0.08)
    body = (emblem(300, 150) + wordmark(W / 2, 990)[0]
            + f'<path d="{tag_v}" fill="{GOLD_LIGHT}" opacity="0.85"/>'
            + '<path d="M470,1352 L580,1352 M620,1352 L730,1352" stroke="url(#goldH)" stroke-width="2"/>'
            + f'<path d="M600,1344 L608,1352 L600,1360 L592,1352 Z" fill="{GOLD}"/>'
            + f'<path d="{hd}" fill="{WHITE}"/>')
    (out / "logo_vertical_green_handle.svg").write_text(svg(W, H, body, bg=GREEN_DEEP), encoding="utf-8")
    W, H = 1800, 700
    hh, _ = text_path(INTER_SB, handle, 52, 702, 630, tracking=0.04, anchor="start")
    tag_h2, _ = text_path(INTER_SB, "у Мечети Пророка", 44, 702, 545, tracking=0.08, anchor="start")
    body = (emblem(110, 70, 0.72) + wordmark(700, 130, size=1.45, align="start")[0]
            + f'<path d="{tag_h2}" fill="{GOLD_LIGHT}" opacity="0.9"/>' + f'<path d="{hh}" fill="{WHITE}"/>')
    (out / "logo_horizontal_green_handle.svg").write_text(svg(W, H, body, bg=GREEN_DEEP), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
