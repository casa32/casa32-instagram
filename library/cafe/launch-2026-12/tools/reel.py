"""15s restaurant launch reel: 6 photo beats x 2.5s (96 BPM bars), hard cuts on the beat, text on from frame 1.
Run from casa32-instagram repo root: python3 /mnt/project-files/instagram/cafe-2026-12/tools/reel.py
Needs /home/user/work/music.wav from music.py (original synthesized track)."""
import sys, os, subprocess, importlib.util
from PIL import Image
sys.path.insert(0, "tools"); import typo
sp = importlib.util.spec_from_file_location("b", "/mnt/project-files/instagram/cafe-2026-12/tools/build.py")
OUT = "/mnt/project-files/instagram/cafe-2026-12"; T = "/home/user/work/reel"; os.makedirs(T, exist_ok=True)
sys.argv = ["x", "preview"]  # build.py runs a step on import; preview is harmless
B = importlib.util.module_from_spec(sp); sp.loader.exec_module(B)
D = 2.5; FPS = 30
SEG = [  # photo, focus_x, focus_y, eng, kor, sub, zoom direction
    ("bbq_set", 0.55, 0.5, None, "가평에서\n닭이 서서 나와요.", None, "in"),
    ("lounge_lakeview", 0.30, 0.5, "River & Fire, 2F", "1층에 이어 2층까지\n식당이 됐거든요.", None, "out"),
    ("shrimp_cream_pasta", 0.5, 0.5, None, "새우는 세다가\n포기했어요.", "새우 크림 치즈 파스타 22,000원", "in"),
    ("seafood_tomato_pasta", 0.5, 0.5, "New", "신입,\n해물 토마토.", "22,000원", "out"),
    ("infinity_pool_2f", 0.42, 0.5, None, "먹고 내려가면\n바로 온수풀이에요.", None, "in"),
    ("bbq_set", 0.5, 0.5, None, "배고픈 친구한테\n이거 보내 보세요.", "밤 10시까지 · 라스트오더 9시 30분", "out"),
]
def shade(im, k=0.58):
    W, H = im.size; g = Image.new("L", (1, H))
    for y in range(H):
        t = y / H; a = 1.0 if t < 0.27 else max(0.0, 1 - (t - 0.27) / 0.16)
        g.putpixel((0, y), int(255 * k * a))
    sh = Image.new("RGBA", (W, H), (20, 12, 6, 0)); sh.putalpha(g.resize((W, H)))
    return Image.alpha_composite(im.convert("RGBA"), sh).convert("RGB")
parts = []
for k, (n, fx, fy, eng, kor, sub, zd) in enumerate(SEG):
    im = B.load(n)
    big = B.fit(im, 2160, 3840, fx, fy)
    big.save(f"{T}/i{k}.jpg", quality=95)
    bg = big.resize((1080, 1920))
    ov = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); nl = kor.count("\n") + 1
    ov = B.bub_lines(ov, kor, 400, 96, 124, n=n)
    if sub: ov = B.plain(ov, sub, 400 + (nl - 1) * 124 + 96, 42, (255, 255, 255), shadow=True)
    ov.save(f"{T}/o{k}.png")
    N = int(D * FPS)
    z = f"1.10-0.10*on/{N}" if zd == "out" else f"1+0.10*on/{N}"
    fade_txt = "" if k == 0 else ",fade=t=in:st=0:d=0.25:alpha=1"
    fc = (f"[0:v]zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={N}:s=1080x1920:fps={FPS}[b];"
          f"[1:v]format=rgba{fade_txt}[o];[b][o]overlay=0:0,format=yuv420p[v]")
    seg = f"{T}/p{k}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", f"{T}/i{k}.jpg", "-loop", "1", "-t", str(D), "-i", f"{T}/o{k}.png",
                    "-filter_complex", fc, "-map", "[v]", "-t", str(D), "-an", "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-r", str(FPS), seg], check=True)
    parts.append(seg)
open(f"{T}/l.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{T}/l.txt", "-i", "/home/user/work/music.wav",
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                f"{OUT}/reel-restaurant-15s.mp4"], check=True)
# cover = beat 1 frame with the hook (grid-safe center)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.2", "-i", f"{OUT}/reel-restaurant-15s.mp4", "-frames:v", "1", "-q:v", "2", f"{OUT}/reel-cover.jpg"], check=True)
# contact sheet: middle frame of each beat
fr = []
for k in range(len(SEG)):
    f = f"{T}/m{k}.jpg"; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(k * D + 1.4), "-i", f"{OUT}/reel-restaurant-15s.mp4", "-frames:v", "1", f], check=True)
    fr.append(Image.open(f).resize((300, 533)))
c = Image.new("RGB", (6 * 300 + 7 * 10, 553), (245, 241, 235))
for i, f in enumerate(fr): c.paste(f, (10 + i * 310, 10))
c.save(f"{OUT}/reel-preview.jpg", quality=88); print("ok")
