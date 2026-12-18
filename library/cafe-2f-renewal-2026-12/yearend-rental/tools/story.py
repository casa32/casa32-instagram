import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from design import *
OUT = "/mnt/project-files/instagram/cafe-2f-rental-2026-12/story"; os.makedirs(OUT, exist_ok=True)
S = [  # v2: hook -> reply bait -> share/send
 ("2f_pool_view_pasta", 1.0, 0.0, "Private Floor   Year End", "이 층 전체를\n우리끼리만 쓴다면?", "까사32 2층, 연말 대관·행사 받아요", 250, "navy", None),
 ("2f_xmas_tree_bbq_window", 0.5, 0.0, "Your Pick", "송년회, 워크숍,\n프러포즈, 생일 파티", "여기서 하신다면 뭐 하실래요? 답장 주세요", 190, "navy", None),
 ("2f_xmas_hall_projector", 0.5, 0.0, "Booking Now", "같이 올 사람한테\n이 스토리 보내 보세요", "대관·행사 문의 DM 또는 031-584-5678", 250, "navy", "팔로우해 두시면 이벤트 소식도 먼저 드려요"),
]
ims = []
for i, (n, fx, fy, eng, kor, sub, top, th, sub2) in enumerate(S, 1):
    im = fit(grade(load(n)), 1080, 1920, fx, fy)
    im = overlay(im, eng, kor, sub, top=top, theme=th, size=80, logo_y=1650, logo_which="white", sub2=sub2)
    im.save(f"{OUT}/{i:02d}.jpg", quality=93, subsampling=0); ims.append(im)
c = Image.new("RGB", (len(ims) * 370 + 10, 670), (245, 241, 235))
for i, im in enumerate(ims): c.paste(im.resize((360, 640)), (10 + i * 370, 15))
c.save("/mnt/project-files/instagram/cafe-2f-rental-2026-12/story-preview.jpg", quality=88)
