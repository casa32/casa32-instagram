import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from design import *
OUT = "/mnt/project-files/instagram/cafe-2f-rental-2026-12/carousel"; os.makedirs(OUT, exist_ok=True)
S = [  # photo, fx, fy, zoom, eng, kor, sub, top, theme, sub2
 ("2f_xmas_tree_bbq_window", 0.5, 0.0, 1.0, "Private Floor   Year End 2026", "이 층을\n통째로 빌려드려요", "까사32 2층 레스토랑, 연말 대관 받아요", 70, "navy", None),
 ("2f_hall_wide", 0.5, 0.0, 1.0, "Parties   Workshops   Celebrations", "송년회, 워크숍,\n생일, 프러포즈까지", "모임 이름만 정해서 오세요", 60, "navy", None),
 ("2f_xmas_wine_table", 0.5, 0.0, 1.0, "Screen Ready", "천장에\n프로젝터도 있어요", "회의 자료도, 생일 축하 영상도 띄울 수 있어요", 820, "white", None),
 ("2f_pool_view_pasta", 0.5, 0.0, 1.0, "Lake   Pool   Tree", "창밖 바로 아래가\n인피니티풀이에요", "단체 사진 배경은 이미 세팅 끝", 50, "navy", None),
 ("2f_window_bbq_pool", 0.32, 0.5, 1.0, "River & Fire   2F", "메뉴는\n레스토랑 그대로", "바베큐 세트, 파스타, 샐러드에 생맥주까지", 60, "navy", None),
 ("2f_table_for_two_pool", 0.5, 0.0, 1.0, "Booking Now", "12월 날짜는\n먼저 묻는 분 거예요", "대관·행사 문의는 DM 또는 031-584-5678", 60, "navy", None),
]
if __name__ == "__main__":
    ims = []
    for i, (n, fx, fy, z, eng, kor, sub, top, th, sub2) in enumerate(S, 1):
        im = fit(grade(load(n)), 1080, 1350, fx, fy, z)
        im = overlay(im, eng, kor, sub, top=top, theme=th, logo_y=1272, logo_which="white", sub2=sub2)
        im.save(f"{OUT}/{i:02d}.jpg", quality=93, subsampling=0); ims.append(im)
    c = Image.new("RGB", (len(ims) * 370 + 10, 472), (245, 241, 235))
    for i, im in enumerate(ims): c.paste(im.resize((360, 450)), (10 + i * 370, 11))
    c.save("/mnt/project-files/instagram/cafe-2f-rental-2026-12/carousel-preview.jpg", quality=88)
