# شخصيات شد الحبل من صور أحمد (خلفية خضرا). كلهم محفوظين باتجاه الشمال، ومعهم نسخة قبضات (_h) بتنحط فوق الحبل
import numpy as np,json,cv2
from PIL import Image
from scipy import ndimage as nd
U='/mnt/user-data/uploads/';O='/home/claude/tops-levels/docs/tv/'
I1,I4,I5,I6='e593988d','5b5ebee4','341d1382','e438de24'
# الاسم: صورة، حدود س، القبضة الأمامية، الخلفية، الطول باللعبة، وجهه لليمين؟
C={'tops':(I4,(20,385),(78,375),(140,390),288,0),'jiddo':(I4,(376,694),(409,379),(470,396),282,0),'teta':(I4,(688,1006),(722,386),(787,400),270,0),'mom':(I4,(1012,1345),(1046,383),(1107,397),286,0),
'dad':(I5,(60,474),(433,348),(370,362),300,1),'sami':(I5,(478,740),(717,418),(682,432),226,1),'lulu':(I5,(738,1022),(1008,418),(977,431),214,1),'ziad':(I5,(1024,1360),(1322,382),(1270,402),248,1),
'uncle':(I6,(60,395),(361,393),(313,416),300,1),'abu':(I6,(722,1040),(1004,402),(940,425),288,1),'delivery':(I6,(1050,1345),(1313,402),(1258,425),262,1),'neighbor':(I1,(110,600),(535,298),(470,328),288,1)}
def key(f):
    a=np.array(Image.open(U+f+'-image.jpg').convert('RGB')).astype(np.float32);bg=np.median(a[:12].reshape(-1,3),0)
    ex=a[...,1]-np.maximum(a[...,0],a[...,2]);full=bg[1]-max(bg[0],bg[2]);al=np.clip(1.12-ex/full*1.25,0,1);al[al<.06]=0
    c=a.copy();un=(a-bg*(1-al[...,None]))/np.maximum(al[...,None],.15);c=np.where(al[...,None]<1,np.clip(un,0,255),a);m=np.maximum(c[...,0],c[...,2]);c[...,1]=np.where(ex>0,np.minimum(c[...,1],m+4),c[...,1])
    return c,al
K={};D={}
def save(c,al,box,nm,H,q=90):
    im=Image.fromarray(np.dstack([c,al*255]).clip(0,255).astype(np.uint8)).crop(box);k=H/im.height;im.resize((round(im.width*k),H),Image.LANCZOS).save(O+nm+'.webp',quality=q,method=6)
for n,(f,(x0,x1),fr,rr,H,flip) in C.items():
    if f not in K:K[f]=key(f)
    c,al=K[f];c=c.copy();x0,x1=max(0,x0-60),x1+60;A=np.zeros_like(al);A[:,x0:x1]=al[:,x0:x1];lab,k=nd.label(A>.3);sz=nd.sum(A>.3,lab,range(1,k+1));w=lab[fr[1]-14:fr[1]+14,fr[0]-14:fr[0]+14];big=np.bincount(w[w>0]).argmax();mk=nd.binary_dilation(lab==big,iterations=3)
    bx=nd.find_objects(lab)[big-1]
    for q in range(1,k+1):                     # نقط العرق (زرقا فاتحة) القريبة بتضل
        z=lab==q
        if q!=big and 25<sz[q-1]<900:
            cy,cx=nd.center_of_mass(z);col=c[z].mean(0)
            if cy<bx[0].start+230 and bx[1].start-25<cx<bx[1].stop+45 and col[2]>col[0]+5 and col[2]>90:mk|=nd.binary_dilation(z,iterations=3)
    A=A*mk
    if n=='ziad':                              # جلده طلع أبيض متل توبس
        g=c.min(2);w=(g>205)&(A>.9);L,k=nd.label(w);sk=np.zeros_like(w)
        for i,o in enumerate(nd.find_objects(L)):
            z=L[o]==i+1;ar=z.sum();cy,cx=nd.center_of_mass(L==i+1)
            teeth=1125<cx<1215 and 300<cy<335 and ar<1600
            if ar>25 and not teeth and cy<642:sk|=(L==i+1)
        so=cv2.GaussianBlur(nd.binary_dilation(sk,iterations=1).astype(np.float32),(0,0),.7)[...,None];lum=(c.mean(2,keepdims=True)/246).clip(0,1.02);tone=np.array([243,184,142.])*lum;ok=(c.min(2)>120)[...,None];c=np.where(ok,c*(1-so)+tone*so,c)
        hair=(c[...,0]>c[...,2]+18)&(c[...,0]<120)&(np.arange(768)[:,None]<350);c[hair]=c[hair]*np.array([.72,.8,.95])
    ys,xs=np.where(A>.1);b=[xs.min(),ys.min(),xs.max()+1,ys.max()+1];W=b[2]-b[0]
    if flip:c=c[:,::-1];A=A[:,::-1];w=c.shape[1];b=[w-b[2],b[1],w-b[0],b[3]];fr=(w-1-fr[0],fr[1]);rr=(w-1-rr[0],rr[1])
    hh=b[3]-b[1];S=2*H;save(c,A,b,'rp/'+n,S)
    yy,xx=np.mgrid[0:768,0:c.shape[1]];r=hh*(.052 if n not in('sami','lulu') else .05);m=np.zeros_like(A)
    for p in (fr,rr):m=np.maximum(m,np.clip((r-np.hypot(xx-p[0],yy-p[1]))/2+.5,0,1))
    save(c,A*m,b,'rp/'+n+'_h',S);k=H/hh;D[n]=[round((b[2]-b[0])*k),H]+[round(v*k) for v in (fr[0]-b[0],fr[1]-b[1],rr[0]-b[0],rr[1]-b[1])]
open(O+'rope.js','w').write('/* شد الحبل: عرض، طول، القبضة الأمامية س ص، الخلفية س ص (بيتولّد من source/tv/rope.py) */\nvar RP='+json.dumps(D,separators=(',',':'))+';\n');print(D)
# وجه الجارة الجديدة
c,al=K[I1];B=np.zeros_like(al);B[:,900:1340]=al[:,900:1340];ys,xs=np.where(B>.1);b=[xs.min(),ys.min(),xs.max()+1,ys.max()+1];save(c,B,b,'ch/neighbor',300)
from PIL import ImageDraw
m=Image.fromarray(np.dstack([c,B*255]).clip(0,255).astype(np.uint8)).crop(b);S=640;o=Image.new('RGBA',(S,S),(0,0,0,0));d=ImageDraw.Draw(o);d.ellipse((6,6,S-6,S-6),fill=(255,214,120,255));k=560/m.width;m=m.resize((560,round(m.height*k)),Image.LANCZOS);t=Image.new('RGBA',(S,S),(0,0,0,0));t.paste(m,(40,58),m);cm=Image.new('L',(S,S),0);ImageDraw.Draw(cm).ellipse((6,6,S-6,S-6),fill=255);o.paste(t,(0,0),Image.fromarray(np.minimum(np.array(cm),np.array(t)[...,3])));ImageDraw.Draw(o).ellipse((8,8,S-8,S-8),outline=(22,32,72,255),width=16);o.resize((160,160),Image.LANCZOS).save(O+'ch/av_neighbor.webp',quality=92)
