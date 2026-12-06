"""Shape text with HarfBuzz and return it as SVG path data (text converted to outlines)."""
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

_cache = {}


def _load(path):
    if path not in _cache:
        blob = hb.Blob.from_file_path(path)
        face = hb.Face(blob)
        font = hb.Font(face)
        tt = TTFont(path)
        _cache[path] = (font, tt, tt.getGlyphSet(), face.upem)
    return _cache[path]


def shape(path, text, size, tracking=0.0):
    """Returns (glyphs, width) in px; glyphs = [(name, x, y)] with y up (font units scaled)."""
    font, tt, gs, upem = _load(path)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": True})
    scale = size / upem
    x = 0.0
    out = []
    order = tt.getGlyphOrder()
    n = len(buf.glyph_infos)
    for k, (info, pos) in enumerate(zip(buf.glyph_infos, buf.glyph_positions)):
        out.append((order[info.codepoint], x + pos.x_offset * scale, pos.y_offset * scale))
        x += pos.x_advance * scale + (tracking * size if k < n - 1 else 0)
    return out, x, scale


def text_path(path, text, size, cx, baseline, tracking=0.0, anchor="middle"):
    """SVG path 'd' for text, horizontally anchored at cx, baseline at y (SVG coords, y down)."""
    font, tt, gs, upem = _load(path)
    glyphs, width, scale = shape(path, text, size, tracking)
    x0 = cx - width / 2 if anchor == "middle" else (cx if anchor == "start" else cx - width)
    pen = SVGPathPen(gs)
    for name, gx, gy in glyphs:
        tp = TransformPen(pen, (scale, 0, 0, -scale, x0 + gx, baseline - gy))
        gs[name].draw(tp)
    return pen.getCommands(), width


def text_bbox(path, text, size, tracking=0.0):
    """(width, ascent_px, descent_px) of the actual ink."""
    from fontTools.pens.boundsPen import BoundsPen
    font, tt, gs, upem = _load(path)
    glyphs, width, scale = shape(path, text, size, tracking)
    ymin, ymax = 0, 0
    for name, gx, gy in glyphs:
        bp = BoundsPen(gs)
        gs[name].draw(bp)
        if bp.bounds:
            ymin = min(ymin, bp.bounds[1] * scale + gy)
            ymax = max(ymax, bp.bounds[3] * scale + gy)
    return width, ymax, -ymin
