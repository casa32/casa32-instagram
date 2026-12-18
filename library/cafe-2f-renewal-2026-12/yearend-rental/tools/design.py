"""CASA32 2F year-end rental set: grading + brand overlay (official logo + Dolce Vita + Pretendard).
Run from casa32-instagram repo root."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps, ImageStat
R = os.getcwd()
SRC = os.path.join(R, "library/cafe-2f-renewal-2026-12/original")
F = lambda n, s: ImageFont.truetype(os.path.join(R, "fonts", n), s)
NAVY = (16, 28, 48); GOLD = (178, 134, 12); WHITE = (255, 255, 255)

def grade(im, warm=1.0):
    im = im.convert("RGB")
    im = ImageOps.autocontrast(im, cutoff=0.4, preserve_tone=True)
    r, g, b = im.split()
    r = r.point(lambda v: min(255, int(v * (1 + 0.035 * warm) + 2)))
    b = b.point(lambda v: int(v * (1 - 0.02 * warm)))
    im = Image.merge("RGB", (r, g, b))
    im = ImageEnhance.Brightness(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.14)
    im = ImageEnhance.Contrast(im).enhance(1.05)
    return im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=55, threshold=3))

def fit(im, W, H, fx=0.5, fy=0.5, zoom=1.0):
    w, h = im.size; s = max(W / w, H / h) * zoom
    im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    x = int((im.width - W) * fx); y = int((im.height - H) * fy)
    return im.crop((x, y, x + W, y + H))

def load(name): return Image.open(os.path.join(SRC, name + ".jpg"))

def _track(d, xy_c, text, font, fill, track, anchor_y):
    cx, y = xy_c; ws = [d.textlength(c, font=font) for c in text]
    x = cx - (sum(ws) + track * (len(text) - 1)) / 2
    for c, w in zip(text, ws):
        d.text((x, y), c, font=font, fill=fill, anchor="ls"); x += w + track

def logo(base, cy, width=300, which="white"):
    p = {"white": "brand/casa32-logo-white.png", "gold": "brand/casa32-logo.png"}[which]
    lg = Image.open(os.path.join(R, p)).convert("RGBA"); lg = lg.resize((width, int(width * lg.height / lg.width)), Image.LANCZOS)
    if which == "white":
        sh = Image.new("RGBA", lg.size, (0, 0, 0, 0)); sh.putalpha(lg.split()[3].point(lambda a: int(a * 0.5)))
        base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)), ((base.width - width) // 2 + 2, cy - lg.height // 2 + 2))
    base.alpha_composite(lg, ((base.width - width) // 2, cy - lg.height // 2))

def overlay(bg, eng, kor, sub=None, top=150, theme="navy", size=78, logo_y=None, logo_which=None, sub2=None, rgba=False):
    """theme navy: dark navy text on bright ceiling with a soft white haze; theme white: white text on a soft dark veil."""
    W, H = bg.size; base = bg.convert("RGBA")
    lines = kor.split("\n"); lh = int(size * 1.28)
    block_h = (70 if eng else 0) + len(lines) * lh + (70 if sub else 0) + (56 if sub2 else 0)
    veil = Image.new("L", (W, H), 0); vd = ImageDraw.Draw(veil)
    vd.rectangle((0, top - 90, W, top + block_h + 120), fill=195 if theme == "navy" else 120)
    veil = veil.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(22)).resize((W, H))
    tint = Image.new("RGBA", (W, H), (250, 248, 244, 0) if theme == "navy" else (12, 16, 26, 0)); tint.putalpha(veil)
    base = Image.alpha_composite(base, tint)
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
    main = NAVY if theme == "navy" else WHITE; acc = GOLD if theme == "navy" else (240, 214, 140)
    y = top
    if eng:
        _track(d, (W / 2, y + 34), eng.upper(), F("DolceVita-Light.ttf", 34), acc + (255,), 7, 0); y += 70
    for ln in lines:
        y += lh; _track(d, (W / 2, y - int(size * 0.25)), ln, F("Pretendard-SemiBold.otf", size), main + (255,), -1, 0)
    if sub:
        y += 22; d.line((W / 2 - 34, y, W / 2 + 34, y), fill=acc + (255,), width=3); y += 52
        _track(d, (W / 2, y), sub, F("Pretendard-Light.otf", 38), main + (240,), 1, 0)
    if sub2:
        y += 56; _track(d, (W / 2, y), sub2, F("Pretendard-Light.otf", 34), main + (230,), 1, 0)
    if theme == "white":
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(txt.split()[3].point(lambda a: int(a * 0.55)))
        base = Image.alpha_composite(base, sh.filter(ImageFilter.GaussianBlur(5)))
    base = Image.alpha_composite(base, txt)
    if logo_y:
        g = Image.new("L", (1, H), 0)
        for yy in range(H - 300, H): g.putpixel((0, yy), int(105 * ((yy - H + 300) / 300) ** 1.4))
        sh = Image.new("RGBA", (W, H), (10, 14, 24, 0)); sh.putalpha(g.resize((W, H))); base = Image.alpha_composite(base, sh)
        logo(base, logo_y, 300 if H > 1400 else 260, logo_which or ("gold" if theme == "navy" else "white"))
    return base if rgba else base.convert("RGB")
