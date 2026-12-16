"""Elegant text overlays for CASA32 (1080x1920 RGBA, transparent).
make(eng, kor, sub=None, pos="low") -> PIL RGBA image
 eng: small English italic line (IBM Plex Sans KR Light), e.g. "Late autumn, Cheongpyeong"
 kor: Korean title (IBM Plex Sans KR Medium; user chose 2026-11-27), use \n for 2 lines
 sub: Korean sub line (small, letter-spaced)
Text sits inside Instagram's safe zone (clear of top bar and bottom UI)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.join(os.path.dirname(__file__), "..", "fonts")
def _f(n, s, w=None):
    f = ImageFont.truetype(os.path.join(D, n), s)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
def _spaced(draw, text, font, y, track, fill, W=1080):
    widths = [draw.textlength(c, font=font) for c in text]
    total = sum(widths) + track * (len(text) - 1); x = (W - total) / 2
    for c, w in zip(text, widths):
        draw.text((x, y), c, font=font, fill=fill); x += w + track
def make_plex(eng, kor, sub=None, pos="low", W=1080, H=1920, bg=None):
    ENG = _f("IBMPlexSansKR-Light.ttf", 34)
    KOR = _f("IBMPlexSansKR-Medium.ttf", 62)
    SUB = _f("IBMPlexSansKR-Regular.ttf", 32)
    BR = _f("CormorantGaramond.ttf", 30, 500)
    lines = kor.split("\n")
    block = 70 + len(lines) * 92 + (80 if sub else 0) + 40
    y0 = {"low": int(H * 0.68) - block, "mid": (H - block) // 2, "high": int(H * 0.17), "bottom": int(H * 0.80) - block}[pos]
    lum = 120
    if bg is not None:
        from PIL import ImageStat
        lum = ImageStat.Stat(bg.convert("L").crop((120, max(0, y0 - 40), W - 120, min(H, y0 + block + 40)))).mean[0]
    a = int(max(35, min(105, 35 + (lum - 70) * 0.55)))  # lighter veil (user 2026-12-08: too dark/dull)
    # soft dark veil behind text for legibility
    veil = Image.new("L", (W, H), 0); vd = ImageDraw.Draw(veil)
    vd.rectangle((0, y0 - 140, W, y0 + block + 120), fill=a)
    vd.rectangle((0, H - 420, W, H), fill=int(a * 0.3))
    veil = veil.filter(ImageFilter.GaussianBlur(120))
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0)); base.putalpha(veil)
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
    y = y0
    if eng: _spaced(d, eng, ENG, y, 2, (255, 255, 255, 230)); y += 78
    for ln in lines:
        _spaced(d, ln, KOR, y, 3, (255, 255, 255, 255)); y += 92
    if sub:
        y += 14; d.line(((W - 56) / 2, y, (W + 56) / 2, y), fill=(255, 255, 255, 200), width=2); y += 30
        _spaced(d, sub, SUB, y, 4, (255, 255, 255, 225))
    _spaced(d, "CASA 32", BR, H - int(H * 0.17), 14, (255, 255, 255, 215))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); shadow.putalpha(txt.split()[3].point(lambda a: int(a * 0.8)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(6))
    out = Image.alpha_composite(base, shadow); return Image.alpha_composite(out, txt)


# --- House style since 2026-12-13 (user picked 여기어때 잘난체 "bubble" look; IBM Plex rejected) ---
_JAL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts", "Jalnan.woff")
def _plain(base, text, cy, size, col=(255, 255, 255, 255), edge=(92, 46, 18, 255), W=1080):
    d = ImageDraw.Draw(base); f = ImageFont.truetype(_JAL, size)
    ws = text.split(" "); gap = size * 0.3; lens = [d.textlength(w, font=f) for w in ws]
    x = (W - sum(lens) - gap * (len(ws) - 1)) / 2
    for w, l in zip(ws, lens):
        d.text((x, cy), w, font=f, fill=col, stroke_width=max(3, size // 9), stroke_fill=edge, anchor="ls"); x += l + gap
    return base
PALETTES = {  # fill, bubble edge  (user 2026-12-13: vary text colour to suit each photo/mood)
    "orange": ((255, 138, 61), (92, 46, 18)), "lemon": ((255, 214, 64), (96, 62, 10)),
    "sky": ((92, 190, 255), (18, 52, 104)), "mint": ((86, 222, 178), (10, 72, 60)),
    "pink": ((255, 122, 164), (96, 28, 62)), "coral": ((255, 104, 88), (98, 30, 22))}
def pick_palette(bg, seed=""):
    """Choose a colour that suits the photo: warm photos get cool text, blue/cool photos warm text, neutral/snow gets pink/coral/orange."""
    import colorsys, zlib
    if bg is None: return "orange"
    r, g, b = [c / 255 for c in bg.convert("RGB").resize((32, 32)).resize((1, 1), Image.BOX).getpixel((0, 0))]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if v < 0.28: opts = ["lemon", "sky", "orange"]
    elif s < 0.16: opts = ["pink", "coral", "orange", "sky"]
    elif 0.45 <= h <= 0.75: opts = ["orange", "lemon", "coral"]
    elif h < 0.17 or h > 0.92: opts = ["sky", "mint", "lemon"]
    else: opts = ["pink", "orange", "sky"]
    return opts[zlib.crc32(seed.encode()) % len(opts)]
# Official brand assets (user 2026-12-16: "로고와 폰트야 앞으로 무조건 이걸로 사용해"):
# Dolce Vita Light = Latin caps only (no Hangul) -> English lines + numbers; Korean stays 잘난체 bubble. Logo replaces the old Cormorant "CASA 32" mark.
_DV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts", "DolceVita-Light.ttf")
_LOGO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand", "casa32-logo-%s.png")
def _brand_line(base, text, cy, size, W=1080):
    f = ImageFont.truetype(_DV, size); t = text.upper()
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    w = d.textlength(t, font=f) + 4 * (len(t) - 1); x = (W - w) / 2
    for ch in t:
        d.text((x, cy), ch, font=f, fill=(255, 255, 255, 255), anchor="ls", stroke_width=1, stroke_fill=(255, 255, 255, 255)); x += d.textlength(ch, font=f) + 4
    shadow = Image.new("RGBA", base.size, (40, 18, 4, 0)); shadow.putalpha(sh.split()[3].point(lambda a: int(a * 0.7)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(4))
    return Image.alpha_composite(Image.alpha_composite(base, shadow), sh)
def _logo(base, cy, W=1080, which="white", width=300):
    if not which: return
    lg = Image.open(_LOGO % which).convert("RGBA"); lg = lg.resize((width, int(width * lg.height / lg.width)), Image.LANCZOS)
    sh = Image.new("RGBA", lg.size, (0, 0, 0, 0)); sh.putalpha(lg.split()[3].point(lambda a: int(a * 0.45)))
    sh = sh.filter(ImageFilter.GaussianBlur(3))
    x, y = (W - lg.width) // 2, cy - lg.height // 2
    base.alpha_composite(sh, (x + 2, y + 2)); base.alpha_composite(lg, (x, y))
def make(eng, kor, sub=None, pos="low", W=1080, H=1920, bg=None, palette=None, logo="white"):
    """Bubble title overlay (orange fill, white ring, brown edge, soft shadow) + plain 잘난체 sub/eng. Same API as before."""
    import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from bubble import bubble
    lines = kor.split("\n"); n = len(lines)
    size = 92 if max(len(l) for l in lines) <= 8 else (82 if max(len(l) for l in lines) <= 11 else 70)
    lh = int(size * 1.22)
    block = (64 if eng else 0) + n * lh + (76 if sub else 0)
    y0 = {"low": int(H * 0.70) - block, "mid": (H - block) // 2, "high": int(H * 0.15), "bottom": int(H * 0.82) - block}[pos]
    fill, edge = PALETTES[palette or os.environ.get("CASA_PALETTE") or pick_palette(bg, kor)]
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    veil = Image.new("L", (W, H), 0); ImageDraw.Draw(veil).rectangle((0, y0 - 60, W, y0 + block + 60), fill=45)
    out.putalpha(veil.filter(ImageFilter.GaussianBlur(90)))
    y = y0
    if eng: out = _brand_line(out, eng, y + 44, 40, W=W); y += 64
    for ln in lines:
        y += lh; out = bubble(out, ln, _JAL, size, y - int(size * 0.18), fill=fill, edge=edge, W=W)
    if sub: out = _plain(out, sub, y + 62, 36, W=W)
    _logo(out, H - int(H * 0.11), W, logo)
    return out
