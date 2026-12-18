import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from design import *
OUT = "/mnt/project-files/instagram/cafe-2f-rental-2026-12/story"; os.makedirs(OUT, exist_ok=True)
S = [
 ("2f_xmas_hall_projector", 0.5, 0.0, "Private Floor   Year End", "이 층을 통째로 쓴다면\n뭐 하실래요?", "까사32 2층 레스토랑, 연말 대관·행사 받아요", 260, "navy", None),
 ("2f_xmas_tree_bbq_window", 0.5, 0.0, "Parties   Workshops   Celebrations", "송년회, 생일, 프러포즈,\n팀 워크숍까지", "뭘 하든 창밖은 청평호예요", 190, "navy", None),
 ("2f_table_for_two_pool", 0.5, 0.0, "Booking Now", "12월 날짜는\n먼저 묻는 분 거예요", "대관·행사 문의 DM 또는 031-584-5678", 250, "navy", "팔로우해 두시면 이벤트 소식도 먼저 드려요"),
]
ims = []
for i, (n, fx, fy, eng, kor, sub, top, th, sub2) in enumerate(S, 1):
    im = fit(grade(load(n)), 1080, 1920, fx, fy)
    im = overlay(im, eng, kor, sub, top=top, theme=th, size=80, logo_y=1650, logo_which="white", sub2=sub2)
    im.save(f"{OUT}/{i:02d}.jpg", quality=93, subsampling=0); ims.append(im)
c = Image.new("RGB", (len(ims) * 370 + 10, 670), (245, 241, 235))
for i, im in enumerate(ims): c.paste(im.resize((360, 640)), (10 + i * 370, 15))
c.save("/mnt/project-files/instagram/cafe-2f-rental-2026-12/story-preview.jpg", quality=88)
