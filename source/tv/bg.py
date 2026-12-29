# خلفية التلفزيون الصافية: نفس خلفية المتجر، بس مرسومة من جديد بدقة كاملة (الأصل 16 كيلو مضغوط)
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFilter
R='/home/claude/tops-levels/docs/';src=np.array(Image.open(R+'picks/img/hero_bg.webp').convert('RGB')).astype(np.float32)
rng=np.random.default_rng(7)
def star(d,x,y,r,a):
    p=[]
    for i in range(8):
        t=i*np.pi/4;q=r if i%2==0 else r*.13;p.append((x+q*np.sin(t),y-q*np.cos(t)))
    d.polygon(p,fill=(255,255,255,a))
def make(W,H,crop,out,q):
    s=src[crop[1]:crop[3],crop[0]:crop[2]];b=cv2.GaussianBlur(s,(0,0),26)
    b=cv2.resize(b,(W,H),interpolation=cv2.INTER_CUBIC);b=cv2.GaussianBlur(b,(0,0),30)
    m=b.mean(2,keepdims=True);b=m+(b-m)*1.18                       # لون أنضف
    b=b.mean((0,1))+(b-b.mean((0,1)))*1.12
    S=2;cx,cy=W/2,H*.47
    ray=Image.new('L',(W,H),0);yy,xx=np.mgrid[0:H,0:W];ang=np.arctan2(yy-cy,xx-cx);rr=np.hypot(xx-cx,yy-cy)/np.hypot(W,H)*2
    L=np.zeros((H,W))
    for i in range(16):
        a=i/16*2*np.pi+rng.uniform(-.1,.1);w=rng.uniform(.018,.06);d=np.abs((ang-a+np.pi)%(2*np.pi)-np.pi);L+=np.clip(1-d/w,0,1)**1.3*rng.uniform(.5,1)
    L*=np.clip((rr-.06)/.25,0,1)*np.clip((1.02-rr)/.75,0,1);b=b+(255-b)*(np.clip(L,0,1)*.2)[...,None]
    st=Image.new('RGBA',(W*S,H*S),(255,255,255,0));d=ImageDraw.Draw(st)
    n=0
    while n<64:
        x,y=rng.uniform(0,W),rng.uniform(0,H)
        if np.hypot((x-cx)/W,(y-cy)/H)<.2:continue
        r=rng.choice([1.6,2.2,3,4.2],p=[.45,.3,.17,.08])*S;d.ellipse((x*S-r,y*S-r,x*S+r,y*S+r),fill=(255,255,255,int(rng.uniform(120,255))));n+=1
    for x,y,r in [(.135,.2,20),(.16,.27,11),(.87,.16,22),(.895,.245,12),(.07,.62,14),(.94,.6,18),(.21,.86,13),(.8,.84,12)]:star(d,x*W*S,y*H*S,r*S*1.25,255)
    st=st.resize((W,H),Image.LANCZOS);al=np.array(st)[...,3].astype(np.float32)/255;gl=cv2.GaussianBlur(al,(0,0),7)*1.1
    A=np.clip(al+gl*.5,0,1)[...,None];b=b+(255-b)*A
    b+=rng.uniform(-.8,.8,b.shape[:2]+(1,))                          # بلا خطوط تدرّج
    Image.fromarray(np.clip(b+.5,0,255).astype(np.uint8)).save(R+'tv/'+out,quality=q,method=6)
make(1920,1080,(0,737,1200,1412),'bg.webp',93);make(1080,1920,(0,8,1200,2142),'bgp.webp',90)
L=Image.open(R+'img/logo.webp').convert('RGBA');L=L.resize((L.width*2,L.height*2),Image.LANCZOS);r,g,b_,a=L.split()
Image.merge('RGBA',(*Image.merge('RGB',(r,g,b_)).filter(ImageFilter.UnsharpMask(2.2,95,2)).split(),a)).save(R+'tv/ch/logo_ar.webp',quality=92,method=6)
