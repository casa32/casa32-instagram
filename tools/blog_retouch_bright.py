import sys; sys.path.insert(1,'tools')
import retouch2_blog as R, typo, glob, numpy as np, cv2
from PIL import Image
OUT=sys.argv[2] if len(sys.argv)>2 else '.'; N='new/photos/KakaoTalk_20261113_'
def pop(a, clip=2.0, vib=0.35, gamma=0.92, bright=1.06):
    u=(np.clip(a,0,1)*255).astype(np.uint8)
    lab=cv2.cvtColor(u,cv2.COLOR_RGB2LAB); L,A,B=cv2.split(lab)
    L=cv2.createCLAHE(clipLimit=clip,tileGridSize=(8,8)).apply(L)
    u=cv2.cvtColor(cv2.merge([L,A,B]),cv2.COLOR_LAB2RGB).astype(np.float32)/255
    u=np.clip(u*bright,0,1)**gamma
    hsv=cv2.cvtColor((u*255).astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32)
    s=hsv[...,1]/255; s=s+vib*s*(1-s)*1.6; hsv[...,1]=np.clip(s,0,1)*255
    u=cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2RGB).astype(np.float32)/255
    # gentle S-curve
    u=u+0.10*(u-0.5)*(1-np.abs(2*u-1))*2
    return np.clip(u,0,1)
def proc(f, W, H, st=True, **k):
    a=R.load(N+f)
    if st:
        try: a=R.straighten(a)
        except Exception as e: print('nost',f,e)
    a=R.tone(a, warmth=0.025, target=0.56, sat=1.0, cyan=0.95, lift=0.0, roll_hi=0.2, soften=0.1)
    a=pop(a,**k)
    return R.crop45(a,W=W,H=H)
if __name__=='__main__':
    P='casa32-cheongpyeong-winter-%s.jpg'
    c=proc('125734003_13.jpg',1080,1080)
    ov=typo.make("Cheongpyeong, early winter","물안개가 먼저\n겨울을 알려요","12월 청평호 계절 리포트 · 까사32",pos="mid",W=1080,H=1080,bg=c)
    Image.alpha_composite(c.convert('RGBA'),ov).convert('RGB').save(OUT+'/'+P%'01-cover',quality=92)
    plan=[('02','125734003.jpg',1080,1350,True,{}),('03','125734003_01.jpg',1080,1350,True,{}),
    ('04','125121418_01.jpg',1080,1350,False,{'gamma':0.85,'bright':1.1}),('05','140133340_17.jpg',1080,810,False,{'gamma':0.88}),('06','125121418.jpg',1080,1350,True,{'clip':1.5}),
    ('07','125734003_05.jpg',1080,1350,True,{}),('08','130319974_02.jpg',1080,1350,False,{'clip':1.5}),('09','125734003_11.jpg',1080,1350,True,{})]
    for n,f,W,H,st,k in plan: proc(f,W,H,st,**k).save(OUT+'/'+P%n,quality=92)
    fs=sorted(glob.glob(OUT+'/*.jpg')); S=Image.new('RGB',(5*300,2*380),'white')
    for kk,f in enumerate(fs):
        im=Image.open(f); im.thumbnail((296,376)); S.paste(im,((kk%5)*300,(kk//5)*380))
    S.save(sys.argv[1]+'/p5sheet2.jpg')
