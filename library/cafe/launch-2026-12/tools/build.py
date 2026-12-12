"""CASA32 2F restaurant (River & Fire) launch drafts, 2026-12.
Run from the casa32-instagram repo root:  python3 /mnt/project-files/instagram/cafe-2026-12/tools/build.py <step>
steps: sizes | carousel | story | preview"""
import sys, os, glob
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
sys.path.insert(0, "tools")
FONT = "bubble"  # user 2026-12-13 picked 여기어때 잘난체 bubble style
import typo
ORIG = "library/cafe/original"
OUT = "/mnt/project-files/instagram/cafe-2026-12"

def grade(im, kind):
    """Bright, warm grade (user 2026-12-08). Food is already well lit: keep its warmth, no gray-world WB."""
    im = ImageOps.exif_transpose(im).convert("RGB")
    if kind == "scene":
        im = ImageOps.autocontrast(im, cutoff=0.4, preserve_tone=True)
        im = ImageEnhance.Brightness(im).enhance(1.08)
        r, g, b = im.split(); r = r.point(lambda v: min(255, int(v * 1.035))); b = b.point(lambda v: int(v * 0.975))
        im = Image.merge("RGB", (r, g, b))
        im = ImageEnhance.Color(im).enhance(1.10)
    else:
        im = ImageEnhance.Brightness(im).enhance(1.04)
        r, g, b = im.split(); r = r.point(lambda v: min(255, int(v * 1.015)))
        im = Image.merge("RGB", (r, g, b))
        im = ImageEnhance.Color(im).enhance(1.05)
    im = ImageEnhance.Contrast(im).enhance(1.03)
    return im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=55, threshold=3))

def fit(im, W, H, fx=0.5, fy=0.5):
    w, h = im.size; s = max(W / w, H / h)
    im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    x = int((im.width - W) * fx); y = int((im.height - H) * fy)
    return im.crop((x, y, x + W, y + H))

def backdrop(im, W, H, top):
    """square photo full-width on a soft blurred version of itself (story)."""
    bg = fit(im, W, H).filter(ImageFilter.GaussianBlur(45))
    bg = Image.blend(bg, Image.new("RGB", bg.size, (255, 244, 228)), 0.18)
    fg = im.resize((W, round(W * im.height / im.width)), Image.LANCZOS)
    bg.paste(fg, (0, top)); return bg

KIND = {"bbq_set": "food", "shrimp_cream_pasta": "food", "seafood_tomato_pasta": "food", "ricotta_salad": "food",
        "lounge_lakeview": "scene", "menu_board": "food", "infinity_pool_2f": "scene"}
FOCUS = {"bbq_set": (0.55, 0.5), "lounge_lakeview": (0.35, 0.5), "infinity_pool_2f": (0.45, 0.5), "menu_board": (0.5, 0.5)}

def load(n): return grade(Image.open(f"{ORIG}/{n}.jpg"), KIND[n])

def sizes():
    for n in KIND:
        im = load(n); fx, fy = FOCUS.get(n, (0.5, 0.5))
        fit(im, 1080, 1350, fx, fy).save(f"library/cafe/feed/{n}.jpg", quality=92, subsampling=0)
        st = backdrop(im, 1080, 1920, 420) if im.height / im.width < 1.2 else fit(im, 1080, 1920, fx, fy)
        st.save(f"library/cafe/story/{n}.jpg", quality=92, subsampling=0)
        print(n)

def over(bg, eng, kor, sub, pos, W, H):
    return Image.alpha_composite(bg.convert("RGBA"), typo.make(eng, kor, sub, pos, W=W, H=H, bg=bg)).convert("RGB")

SLIDES = [  # (photo, eng, kor, sub, pos)
    ("bbq_set", "River & Fire, 2F", "닭이 서서 나와요.", "1층에 이어 2층까지 레스토랑 됐어요  ·  1 / 7", "bottom"),
    ("lounge_lakeview", None, "자리 경쟁 1순위는\n창가예요.", "청평호 뷰는 따로 안 받아요  ·  2 / 7", "high"),
    ("shrimp_cream_pasta", None, "새우 몇 마리냐고요?\n세다가 포기했어요.", "새우 크림 치즈 파스타 22,000원  ·  3 / 7", "bottom"),
    ("seafood_tomato_pasta", "New", "신입 소개합니다.\n해물 토마토 파스타.", "22,000원  ·  4 / 7", "bottom"),
    ("ricotta_salad", None, "양심용 메뉴도\n준비했어요.", "리코타 샐러드 20,000원  ·  5 / 7", "bottom"),
    ("menu_board", None, "고르다 배고파지는 메뉴판", "캡처해 두세요  ·  6 / 7", "top"),
    ("infinity_pool_2f", None, "수영하고, 먹고,\n또 수영하는 코스예요.", "밤 10시까지 · 라스트오더 9시 30분  ·  7 / 7", "high"),
]

JAL = "fonts/Jalnan.woff"
# text color per photo mood (user 2026-12-13: vary colors to match photo/mood): (fill, ring, edge)
PAL = {"bbq_set": ((255, 138, 61), (255, 255, 255), (92, 46, 18)),            # grill orange
       "lounge_lakeview": ((90, 180, 240), (255, 255, 255), (22, 52, 92)),     # lake blue
       "shrimp_cream_pasta": ((255, 200, 70), (255, 255, 255), (110, 70, 20)), # butter yellow
       "seafood_tomato_pasta": ((238, 70, 55), (255, 255, 255), (90, 22, 14)), # tomato red
       "ricotta_salad": ((120, 200, 90), (255, 255, 255), (34, 78, 30)),      # fresh green
       "menu_board": ((255, 176, 60), (255, 255, 255), (96, 56, 16)),          # gold
       "infinity_pool_2f": ((60, 170, 255), (255, 255, 255), (14, 46, 96))}    # pool blue
def bub_lines(base, kor, cy, size, lh, n=None, **kw):
    if n in PAL: kw.setdefault("fill", PAL[n][0]); kw.setdefault("ring", PAL[n][1]); kw.setdefault("edge", PAL[n][2])
    from bubble import bubble
    for i, ln in enumerate(kor.split("\n")): base = bubble(base, ln, JAL, size, cy + i * lh, **kw)
    return base
def plain(base, text, cy, size, col, shadow=False):
    from PIL import ImageDraw, ImageFont
    base = base.convert("RGBA"); f = ImageFont.truetype(JAL, size); d = ImageDraw.Draw(base)
    ws = text.split(" "); gap = size * 0.3; lens = [d.textlength(w, font=f) for w in ws]; x = (base.width - sum(lens) - gap * (len(ws) - 1)) / 2
    for w, l in zip(ws, lens):
        if shadow: d.text((x, cy), w, font=f, fill=col, stroke_width=4, stroke_fill=(92, 46, 18), anchor="ls")
        else: d.text((x, cy), w, font=f, fill=col, anchor="ls")
        x += l + gap
    return base
def slide_bubble(n, kor, sub, pos):
    nl = kor.count("\n") + 1
    if pos == "bottom":
        out = Image.new("RGB", (1080, 1350), IVORY); out.paste(fit(load(n), 1080, 990, *FOCUS.get(n, (0.5, 0.5))), (0, 0))
        cy = 1105 if nl == 2 else 1140
        out = bub_lines(out, kor, cy, 74 if nl == 2 else 88, 96, n=n)
        out = plain(out, sub, cy + (nl - 1) * 96 + 92, 34, MUTED)
    else:
        out = Image.open(f"library/cafe/feed/{n}.jpg")
        cy = 125 if pos == "top" else 250
        out = bub_lines(out, kor, cy, 72 if pos == "top" else 84, 104, n=n)
        out = plain(out, sub, cy + (nl - 1) * 104 + 84, 36, (255, 255, 255), shadow=True)
    return out.convert("RGB")

def carousel():
    d = f"{OUT}/carousel"; os.makedirs(d, exist_ok=True)
    for i, (n, eng, kor, sub, pos) in enumerate(SLIDES, 1):
        bg = Image.open(f"library/cafe/feed/{n}.jpg")
        if FONT == "bubble":
            out = slide_bubble(n, kor, sub, pos)
        elif pos == "top":  # menu board: small text band at very top, keep menu readable
            out = top_band(bg, kor, sub)
        elif pos == "bottom":  # food: photo + ivory band, legible and menu-like
            out = band(load(n), eng, kor, sub, FOCUS.get(n, (0.5, 0.5)))
        else:
            bg = darken_top(bg, 0.42)
            out = over(bg, eng, kor, sub, pos, 1080, 1350)
        out.save(f"{d}/{i:02d}.jpg", quality=93, subsampling=0)

IVORY = (247, 241, 231); INK = (43, 36, 32); MUTED = (128, 110, 96); GOLD = (170, 128, 70)
def band(im, eng, kor, sub, focus, W=1080, H=1350, PH=990):
    from PIL import ImageDraw
    out = Image.new("RGB", (W, H), IVORY); out.paste(fit(im, W, PH, focus[0], 0.5), (0, 0))
    d = ImageDraw.Draw(out)
    K = typo._f("IBMPlexSansKR-Medium.ttf", 50); S = typo._f("IBMPlexSansKR-Regular.ttf", 26)
    E_ = typo._f("CormorantGaramond-Italic.ttf", 32)
    lines = kor.split("\n"); y = PH + 40
    if eng: typo._spaced(d, eng, E_, y - 6, 2, GOLD, W); y += 44
    else: y += 14
    for ln in lines: typo._spaced(d, ln, K, y, 2, INK, W); y += 68
    typo._spaced(d, sub, S, y + 14, 3, MUTED, W)
    return out

def darken_top(bg, k):
    from PIL import ImageDraw
    W, H = bg.size; g = Image.new("L", (1, H))
    for y in range(H): g.putpixel((0, y), int(255 * k * max(0, 1 - y / (H * 0.55)) ** 1.3))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0)); shade.putalpha(g.resize((W, H)))
    return Image.alpha_composite(bg.convert("RGBA"), shade).convert("RGB")

def top_band(bg, kor, sub):
    from PIL import ImageDraw
    W, H = bg.size; im = bg.convert("RGBA")
    veil = Image.new("L", (W, H), 0); ImageDraw.Draw(veil).rectangle((0, 0, W, 210), fill=120)
    veil = veil.filter(ImageFilter.GaussianBlur(60))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0)); shade.putalpha(veil)
    im = Image.alpha_composite(im, shade); d = ImageDraw.Draw(im)
    K = typo._f("IBMPlexSansKR-Medium.ttf", 54); S = typo._f("IBMPlexSansKR-Regular.ttf", 28)
    typo._spaced(d, kor, K, 52, 3, (255, 255, 255, 255), W)
    typo._spaced(d, sub, S, 132, 4, (255, 255, 255, 225), W)
    return im.convert("RGB")

STORY = [  # (photo, eng, kor, sub, pos)
    ("lounge_lakeview", "River & Fire, 2F", "까사 2층에 새로 생긴 거\n보셨어요?", "1층에 이어 2층도 레스토랑이에요", "high"),
    ("bbq_set", None, "닭이 서서 나와요.", "치킨 바베큐 세트 77,000원", "high"),
    ("menu_board", None, "고르다 배고파지는 메뉴판", "밤 10시까지 · 라스트오더 9시 30분", "high"),
]

def story():
    d = f"{OUT}/story"; os.makedirs(d, exist_ok=True)
    for i, (n, eng, kor, sub, pos) in enumerate(STORY, 1):
        bg = Image.open(f"library/cafe/story/{n}.jpg")
        if n == "menu_board":
            im = load(n); bg = fit(im, 1080, 1920).filter(ImageFilter.GaussianBlur(40))
            bg = Image.blend(bg, Image.new("RGB", bg.size, (255, 244, 228)), 0.15)
            fg = im.resize((960, round(960 * im.height / im.width)), Image.LANCZOS); bg.paste(fg, (60, 470))
            out = top_story(bg, kor, sub)
        elif n == "bbq_set":
            out = top_story(bg, kor, sub, low="이거 누구랑 드실지 답장 주세요")
        else:
            out = over(bg, eng, kor, sub, pos, 1080, 1920)
        out.save(f"{d}/{i:02d}.jpg", quality=93, subsampling=0)

def top_story(bg, kor, sub, low=None):
    from PIL import ImageDraw
    W, H = bg.size; im = bg.convert("RGBA"); d = ImageDraw.Draw(im)
    K = typo._f("IBMPlexSansKR-Medium.ttf", 60); S = typo._f("IBMPlexSansKR-Regular.ttf", 32)
    B = typo._f("CormorantGaramond.ttf", 30, 500)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for dd, col in ((sd, (0, 0, 0, 150)), (d, (255, 255, 255, 255))):
        typo._spaced(dd, kor, K, 270, 3, col, W)
        typo._spaced(dd, sub, S, 362, 4, col if dd is sd else (255, 255, 255, 230), W)
        if low: typo._spaced(dd, low, typo._f("IBMPlexSansKR-Medium.ttf", 40), 1535, 3, col, W)
        typo._spaced(dd, "CASA 32", B, H - 270, 14, col if dd is sd else (255, 255, 255, 215), W)
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    return Image.alpha_composite(Image.alpha_composite(bg.convert("RGBA"), sh), im).convert("RGB")

def preview():
    for name, files, (w, h), cols in (("carousel", sorted(glob.glob(f"{OUT}/carousel/*.jpg")), (360, 450), 4),
                                      ("story", sorted(glob.glob(f"{OUT}/story/*.jpg")), (360, 640), 3)):
        rows = (len(files) + cols - 1) // cols; c = Image.new("RGB", (cols * w + (cols + 1) * 12, rows * h + (rows + 1) * 12), (245, 241, 235))
        for i, f in enumerate(files):
            c.paste(Image.open(f).resize((w, h), Image.LANCZOS), (12 + (i % cols) * (w + 12), 12 + (i // cols) * (h + 12)))
        c.save(f"{OUT}/{name}-preview.jpg", quality=88); print(f"{OUT}/{name}-preview.jpg")

{"sizes": sizes, "carousel": carousel, "story": story, "preview": preview}[sys.argv[1]]()
