"""Bubble (puffy sticker) text: colored fill + white ring + dark outline + soft drop shadow.
bubble(base_rgba, text, font_path, size, cy, fill, ring, edge) -> RGBA. Handles fonts with no space glyph."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
def _words(d, text, font, gap):
    ws = text.split(" "); lens = [d.textlength(w, font=font) for w in ws]
    return ws, lens, sum(lens) + gap * (len(ws) - 1)
def bubble(base, text, font_path, size, cy, fill=(255, 138, 61), ring=(255, 255, 255), edge=(92, 46, 18), W=None, ring_w=None):
    font = ImageFont.truetype(font_path, size); base = base.convert("RGBA"); W = W or base.width
    rw = ring_w or max(3, size // 14); ew = rw + max(3, size // 16)
    tmp = ImageDraw.Draw(Image.new("L", (1, 1))); gap = size * 0.28
    ws, lens, tot = _words(tmp, text, font, gap)
    def draw(layer, col, sw, scol, dx=0, dy=0):
        d = ImageDraw.Draw(layer); x = (W - tot) / 2 + dx
        for w, l in zip(ws, lens):
            d.text((x, cy + dy), w, font=font, fill=col, stroke_width=sw, stroke_fill=scol, anchor="ls"); x += l + gap
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0)); draw(sh, (40, 18, 4, 140), ew, (40, 18, 4, 140), 3, size // 10)
    sh = sh.filter(ImageFilter.GaussianBlur(size / 14))
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw(lay, edge, ew, edge); draw(lay, ring, rw, ring); draw(lay, fill, 0, fill)
    return Image.alpha_composite(Image.alpha_composite(base, sh), lay)
