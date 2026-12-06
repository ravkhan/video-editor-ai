"""Render transparent 1080x1920 PNG overlays (titles, subtitles, end card) for the Sadaka Medina promo."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
GOLD = (226, 186, 98)
GOLD_LIGHT = (245, 214, 140)
GREEN = (12, 58, 44)
WHITE = (255, 255, 255)
CREAM = (246, 241, 231)
INK = (11, 61, 44)        # dark green text, as in the logo
GOLD_DEEP = (166, 120, 46)

INTER_XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
INTER_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
INTER_MD = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
ARABIC = "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf"
LOGO = Path(__file__).resolve().parent / "logo" / "export" / "cream_a_t3.png"


def round_logo(d):
    """The round light calligraphy logo (umbrella, «на святых землях») as a d×d RGBA disc with a soft shadow margin."""
    m = 40
    im = Image.open(LOGO).convert("RGBA").resize((d, d), Image.LANCZOS)
    mask = Image.new("L", (d * 4, d * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, d * 4 - 1, d * 4 - 1), fill=255)
    im.putalpha(mask.resize((d, d), Image.LANCZOS))
    out = Image.new("RGBA", (d + 2 * m, d + 2 * m), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((m, m + 10, m + d, m + d + 10), fill=(0, 0, 0, 90))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    out.alpha_composite(im, (m, m))
    return out


def paste_center(img, piece, cx, cy):
    img.alpha_composite(piece, (cx - piece.width // 2, cy - piece.height // 2))


def font(path, size):
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


def text_w(draw, s, f):
    b = draw.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


def shadowed_text(img, xy, s, f, fill, anchor="mm", blur=10, shadow=(0, 0, 0, 200), **kw):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 3, xy[1] + 4), s, font=f, fill=shadow, anchor=anchor, **kw)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(sh)
    ImageDraw.Draw(img).text(xy, s, font=f, fill=fill, anchor=anchor, **kw)


def ornament(draw, cx, y, half=170, color=GOLD):
    draw.line([(cx - half, y), (cx - 22, y)], fill=color, width=3)
    draw.line([(cx + 22, y), (cx + half, y)], fill=color, width=3)
    d = 12
    draw.polygon([(cx, y - d), (cx + d, y), (cx, y + d), (cx - d, y)], fill=color)


def subtitle(lines, accent=None, kicker=None):
    """Lower-third caption: cream rounded plate with gold border, gold kicker, dark green text, accents in gold."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(INTER_XB, 62)
    fk = font(INTER_SB, 34)
    line_h = 80
    pad_x, pad_y = 48, 40
    max_w = max(text_w(d, l, f) for l in lines)
    box_w = min(W - 80, max_w + pad_x * 2)
    kick_h = 58 if kicker else 0
    box_h = pad_y * 2 + line_h * len(lines) + kick_h - 6
    x0 = (W - box_w) // 2
    y1 = H - 330
    y0 = y1 - box_h

    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 10, x0 + box_w, y1 + 10], 34, fill=(0, 0, 0, 90))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d.rounded_rectangle([x0, y0, x0 + box_w, y1], 34, fill=CREAM + (242,), outline=GOLD + (255,), width=4)

    y = y0 + pad_y
    if kicker:
        d.text((W // 2, y + 18), kicker.upper(), font=fk, fill=GOLD_DEEP, anchor="mm")
        y += kick_h
    accent = accent or []
    for l in lines:
        # draw word by word so accent words can be gold
        words = l.split(" ")
        x = (W - f.getlength(l)) / 2
        for i, wd in enumerate(words):
            piece = wd + (" " if i < len(words) - 1 else "")
            col = GOLD_DEEP if wd.strip(".,!—«»") in accent else INK
            d.text((x, y + line_h // 2), piece, font=f, fill=col, anchor="lm")
            x += f.getlength(piece)
        y += line_h
    return img


def light_wash(top_alpha=235, until=1150):
    """Cream gradient from the top of the frame, so dark green text reads over the video."""
    grad = Image.new("L", (1, H))
    for yy in range(H):
        grad.putpixel((0, yy), int(top_alpha * max(0.0, 1 - yy / until) ** 0.8))
    return Image.merge("RGBA", [Image.new("L", (W, H), c) for c in CREAM] + [grad.resize((W, H))])


def title_card():
    img = light_wash()
    d = ImageDraw.Draw(img)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([70, 568, W - 70, 942], 40, fill=(0, 0, 0, 70))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d.rounded_rectangle([70, 560, W - 70, 932], 40, fill=CREAM + (238,), outline=GOLD + (255,), width=4)
    paste_center(img, round_logo(360), W // 2, 330)
    d.text((W // 2, 640), "ВАША САДАКА", font=font(INTER_XB, 112), fill=INK, anchor="mm")
    d.text((W // 2, 748), "НА СВЯТЫХ ЗЕМЛЯХ", font=font(INTER_SB, 54), fill=GOLD_DEEP, anchor="mm")
    ornament(d, W // 2, 822, half=150, color=GOLD)
    d.text((W // 2, 885), "Медина · Мекка", font=font(INTER_SB, 44), fill=INK, anchor="mm")
    return img


def brand_tag():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(INTER_SB, 30)
    s = "ВАША САДАКА"
    tw = text_w(d, s, f)
    x0, y0 = 54, 96
    d.rounded_rectangle([x0, y0, x0 + tw + 100, y0 + 62], 31, fill=CREAM + (235,), outline=GOLD + (255,), width=2)
    lg = round_logo(56)
    img.alpha_composite(lg, (x0 + 6 - 40, y0 + 3 - 40))
    d.text((x0 + 78, y0 + 31), s, font=f, fill=INK, anchor="lm")
    return img


def end_card(cta):
    img = Image.new("RGBA", (W, H), CREAM + (228,))
    d = ImageDraw.Draw(img)
    paste_center(img, round_logo(330), W // 2, 330)
    ornament(d, W // 2, 530)
    y = 630
    for l in cta["headline"]:
        d.text((W // 2, y), l, font=font(INTER_XB, 84), fill=INK, anchor="mm")
        y += 100
    y += 40
    fb = font(INTER_SB, 46)
    block_w = max(text_w(d, it, fb) for it in cta["bullets"])
    for item in cta["bullets"]:
        x = (W - block_w) // 2 + 28
        d.polygon([(x - 44, y), (x - 32, y + 12), (x - 44, y + 24), (x - 56, y + 12)], fill=GOLD)
        d.text((x, y + 12), item, font=fb, fill=INK, anchor="lm")
        y += 78
    y += 60
    fbtn = font(INTER_XB, 50)
    bw = text_w(d, cta["button"], fbtn) + 120
    bx = (W - bw) // 2
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([bx, y + 10, bx + bw, y + 120], 55, fill=(0, 0, 0, 90))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d.rounded_rectangle([bx, y, bx + bw, y + 110], 55, fill=INK, outline=GOLD, width=3)
    d.text((W // 2, y + 55), cta["button"], font=fbtn, fill=CREAM, anchor="mm")
    if cta.get("contact"):
        d.text((W // 2, y + 190), cta["contact"], font=font(INTER_XB, 52), fill=GOLD_DEEP, anchor="mm")
    d.text((W // 2, H - 230), cta["footer"], font=font(INTER_MD, 38), fill=INK, anchor="mm")
    return img


def main(cfg_path, out_dir):
    cfg = json.loads(Path(cfg_path).read_text(encoding="utf-8"))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    title_card().save(out / "title.png")
    brand_tag().save(out / "brand.png")
    end_card(cfg["cta"]).save(out / "end.png")
    for i, seg in enumerate(cfg["segments"]):
        if seg.get("caption"):
            c = seg["caption"]
            subtitle(c["lines"], c.get("accent"), c.get("kicker")).save(out / f"cap_{i:02d}.png")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
