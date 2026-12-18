"""15s 연말 대관 reel: 6 beats x 2.5s, slow push/pan, brand text from frame 1. Run from casa32-instagram root after music.py."""
import sys, os, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from design import *
OUT = "/mnt/project-files/instagram/cafe-2f-rental-2026-12"; T = "/home/user/work/reel"; os.makedirs(T, exist_ok=True)
D = 2.5; FPS = 30; N = int(D * FPS)
SEG = [  # photo, mode, eng, kor, sub, top, logo  — 8 beats x 2.5s = 20s; strongest shot first (pool + lake)
 ("2f_pool_view_pasta", "in", "Private Floor", "이 층 전체를\n우리끼리만 쓴다면?", None, 300, False),
 ("2f_xmas_hall_bbq", "out", "Year End 2026", "진짜 돼요.\n통째로 빌려드려요", "까사32 2층 레스토랑 연말 대관", 300, False),
 ("2f_hall_wide", "pan", "01", "송년회", "올해 고생한 팀한테 호수 뷰 한 번", 300, False),
 ("2f_xmas_wine_table", "in", "02", "워크숍", "천장에 프로젝터 있어요", 1000, False),
 ("2f_table_for_two_pool", "out", "03", "프러포즈", "창밖은 청평호, 아래는 인피니티풀", 300, False),
 ("2f_window_bbq_pool", "in", "04", "생일 파티", "메뉴는 레스토랑 그대로", 300, False),
 ("2f_xmas_tree_bbq_window", "out", "Your Pick", "여기서 하신다면\n몇 번이세요?", "댓글로 번호만 남겨 주세요", 300, False),
 ("2f_xmas_hall_projector", "in", "Booking Now", "단톡방에 이 영상\n던져 보세요", "대관·행사 문의 DM 또는 031-584-5678", 300, True),
]
parts = []
for k, (n, mode, eng, kor, sub, top, lg) in enumerate(SEG):
    im = grade(load(n))
    th = "white" if top > 800 else "navy"
    ov = overlay(Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)), eng, kor, sub, top=top, theme=th, size=118 if len(kor) <= 5 else 84, rgba=True, sub2=" " if lg else None)
    if lg:  # soft light patch so the gold logo reads over the lake/mountain
        from PIL import ImageDraw as _D, ImageFilter as _F
        m = Image.new("L", (1080, 1920), 0); _D.Draw(m).rectangle((190, top + 400, 890, top + 545), fill=200)
        m = m.resize((270, 480)).filter(_F.GaussianBlur(14)).resize((1080, 1920))
        pt = Image.new("RGBA", (1080, 1920), (250, 248, 244, 0)); pt.putalpha(m); ov = Image.alpha_composite(ov, pt)
        logo(ov, top + 470, 300, "gold")
    ov.save(f"{T}/o{k}.png")
    if mode == "pan":
        big = fit(im, 1, 1920 * 2, 0.5, 0.5) if False else None
        s = 3840 / im.height; big = im.resize((round(im.width * s), 3840), Image.LANCZOS); big.save(f"{T}/i{k}.jpg", quality=94)
        bw = big.width
        fc = (f"[0:v]crop=w=2160:h=3840:x='({bw}-2160)*(0.15+0.55*t/{D})':y=0,scale=1080:1920,fps={FPS}[b];"
              f"[1:v]format=rgba[o];[b][o]overlay=0:0,format=yuv420p[v]")
        inp = ["-loop", "1", "-framerate", str(FPS), "-t", str(D), "-i", f"{T}/i{k}.jpg"]
    else:
        fit(im, 2160, 3840, {"2f_window_bbq_pool": 0.32, "2f_pool_view_pasta": 1.0}.get(n, 0.5), 0.5).save(f"{T}/i{k}.jpg", quality=94)
        z = f"1.10-0.10*on/{N}" if mode == "out" else f"1+0.10*on/{N}"
        fc = (f"[0:v]zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={N}:s=1080x1920:fps={FPS}[b];"
              f"[1:v]format=rgba[o];[b][o]overlay=0:0,format=yuv420p[v]")
        inp = ["-loop", "1", "-i", f"{T}/i{k}.jpg"]
    seg = f"{T}/p{k}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-loop", "1", "-t", str(D), "-i", f"{T}/o{k}.png",
                    "-filter_complex", fc, "-map", "[v]", "-t", str(D), "-an", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-r", str(FPS), seg], check=True)
    parts.append(seg)
open(f"{T}/l.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{T}/l.txt", "-i", "/home/user/work/music20.wav",
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"{OUT}/reel-yearend-20s.mp4"], check=True)
# cover: beat 2 still with the clearest message
c = fit(grade(load("2f_xmas_hall_bbq")), 1080, 1920, 0.5, 0.5)
overlay(c, "Private Floor   Year End 2026", "이 층을 통째로\n빌릴 수 있어요", "까사32 2층 연말 대관·행사", top=330, theme="navy", size=84, logo_y=1540, logo_which="white").save(f"{OUT}/reel-cover.jpg", quality=93)
fr = []
for k in range(len(SEG)):
    f = f"{T}/m{k}.jpg"; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(k * D + 1.3), "-i", f"{OUT}/reel-yearend-20s.mp4", "-frames:v", "1", f], check=True)
    fr.append(Image.open(f).resize((300, 533)))
cs = Image.new("RGB", (len(SEG) * 310 + 10, 553), (245, 241, 235))
for i, f in enumerate(fr): cs.paste(f, (10 + i * 310, 10))
cs.save(f"{OUT}/reel-preview.jpg", quality=88); print("ok")
