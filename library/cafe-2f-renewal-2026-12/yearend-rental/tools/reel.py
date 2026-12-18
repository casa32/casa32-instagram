"""15s 연말 대관 reel: 6 beats x 2.5s, slow push/pan, brand text from frame 1. Run from casa32-instagram root after music.py."""
import sys, os, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from design import *
OUT = "/mnt/project-files/instagram/cafe-2f-rental-2026-12"; T = "/home/user/work/reel"; os.makedirs(T, exist_ok=True)
D = 2.5; FPS = 30; N = int(D * FPS)
SEG = [  # photo, mode, eng, kor, sub, top, logo
 ("2f_hall_wide", "pan", "Year End 2026", "올해 송년회 장소,\n아직 투표 중이세요?", None, 300, False),
 ("2f_xmas_hall_bbq", "in", "Private Floor", "이 층을 통째로\n빌릴 수 있어요", None, 300, False),
 ("2f_xmas_wine_table", "out", "Workshops", "송년회도, 워크숍도", "천장에 프로젝터도 있어요", 1000, False),
 ("2f_table_for_two_pool", "in", "Celebrations", "생일도, 프러포즈도", "창밖은 청평호, 아래는 인피니티풀", 300, False),
 ("2f_window_bbq_pool", "out", "River & Fire   2F", "메뉴는\n레스토랑 그대로", "바베큐 세트부터 파스타까지", 300, False),
 ("2f_pool_view_pasta", "in", "Booking Now", "12월 날짜는\n먼저 묻는 분 거예요", "대관·행사 문의 DM 또는 031-584-5678", 300, True),
]
parts = []
for k, (n, mode, eng, kor, sub, top, lg) in enumerate(SEG):
    im = grade(load(n))
    th = "white" if top > 800 else "navy"
    ov = overlay(Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)), eng, kor, sub, top=top, theme=th, size=84, rgba=True, sub2=" " if lg else None)
    if lg: logo(ov, top + 470, 280, "gold")
    ov.save(f"{T}/o{k}.png")
    if mode == "pan":
        big = fit(im, 1, 1920 * 2, 0.5, 0.5) if False else None
        s = 3840 / im.height; big = im.resize((round(im.width * s), 3840), Image.LANCZOS); big.save(f"{T}/i{k}.jpg", quality=94)
        bw = big.width
        fc = (f"[0:v]crop=w=2160:h=3840:x='({bw}-2160)*(0.15+0.55*t/{D})':y=0,scale=1080:1920,fps={FPS}[b];"
              f"[1:v]format=rgba[o];[b][o]overlay=0:0,format=yuv420p[v]")
        inp = ["-loop", "1", "-framerate", str(FPS), "-t", str(D), "-i", f"{T}/i{k}.jpg"]
    else:
        fit(im, 2160, 3840, 0.5 if n != "2f_window_bbq_pool" else 0.32, 0.5).save(f"{T}/i{k}.jpg", quality=94)
        z = f"1.10-0.10*on/{N}" if mode == "out" else f"1+0.10*on/{N}"
        fc = (f"[0:v]zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={N}:s=1080x1920:fps={FPS}[b];"
              f"[1:v]format=rgba[o];[b][o]overlay=0:0,format=yuv420p[v]")
        inp = ["-loop", "1", "-i", f"{T}/i{k}.jpg"]
    seg = f"{T}/p{k}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-loop", "1", "-t", str(D), "-i", f"{T}/o{k}.png",
                    "-filter_complex", fc, "-map", "[v]", "-t", str(D), "-an", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-r", str(FPS), seg], check=True)
    parts.append(seg)
open(f"{T}/l.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{T}/l.txt", "-i", "/home/user/work/music2.wav",
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"{OUT}/reel-yearend-15s.mp4"], check=True)
# cover: beat 2 still with the clearest message
c = fit(grade(load("2f_xmas_hall_bbq")), 1080, 1920, 0.5, 0.5)
overlay(c, "Private Floor   Year End 2026", "이 층을 통째로\n빌릴 수 있어요", "까사32 2층 연말 대관·행사", top=330, theme="navy", size=84, logo_y=1540, logo_which="white").save(f"{OUT}/reel-cover.jpg", quality=93)
fr = []
for k in range(len(SEG)):
    f = f"{T}/m{k}.jpg"; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(k * D + 1.3), "-i", f"{OUT}/reel-yearend-15s.mp4", "-frames:v", "1", f], check=True)
    fr.append(Image.open(f).resize((300, 533)))
cs = Image.new("RGB", (6 * 310 + 10, 553), (245, 241, 235))
for i, f in enumerate(fr): cs.paste(f, (10 + i * 310, 10))
cs.save(f"{OUT}/reel-preview.jpg", quality=88); print("ok")
