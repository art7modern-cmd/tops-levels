import cv2,numpy as np
from PIL import Image,ImageOps
from scipy import ndimage as nd
O='/home/claude/tops-levels/modules/home/'
U='/mnt/user-data/uploads/'
def cut(f,boxes):
    a=np.array(ImageOps.exif_transpose(Image.open(U+f)).convert('RGB')).astype(int);H,W=a.shape[:2];r,g,b=a[...,0],a[...,1],a[...,2]
    mag=(np.minimum(r,b)-g>95)&(abs(r-b)<75)
    mag|=(r>225)&(b>150)&(g<150)
    dark=(a.max(2)<150)&~mag
    lab,_=nd.label(~dark);out=lab==lab[2,2]
    tr=out|nd.binary_opening(mag&(np.minimum(r,b)-g>150),iterations=1)
    k=~tr;k=nd.binary_opening(k,iterations=1)
    for n,(x0,y0,x1,y1) in boxes.items():
        m=k[y0:y1,x0:x1];l,c=nd.label(m);s=nd.sum(m,l,range(1,c+1));m=np.isin(l,[i+1 for i,v in enumerate(s) if v>250])
        c=a[y0:y1,x0:x1].astype(np.uint8).copy()
        # تنظيف الحافة الزهرية
        core=nd.binary_erosion(m,iterations=2);sp=m&~core&(np.minimum(c[...,0],c[...,2]).astype(int)-c[...,1]>25);c[sp]=(22,32,72)
        idx=nd.distance_transform_edt(~m,return_indices=True)[1];c=c[idx[0],idx[1]]
        al=cv2.GaussianBlur((m*255).astype(np.uint8),(0,0),.8)
        im=Image.fromarray(np.dstack([c,al]));im=im.crop(im.getchannel('A').getbbox());q=max(im.size);o=Image.new('RGBA',(q,q));o.paste(im,((q-im.width)//2,(q-im.height)//2));o.resize((216,216),Image.LANCZOS).save(O+n+'.webp',quality=90,method=6)
cut('f5d90432-image.jpg',{'g1':(60,40,500,500),'g2':(560,40,980,500),'g3':(60,560,500,960),'gar':(560,540,980,970)})
cut('432822ad-image.jpg',{'kids':(50,40,340,335),'cards':(380,40,680,335),'money':(690,40,980,335),'mak':(50,380,340,670),'ramadan':(400,370,650,670),'msg':(690,420,980,640)})
s=Image.new('RGB',(216*5,432),'#4aa8ee')
for i,n in enumerate('g1 g2 g3 gar kids cards money mak ramadan msg'.split()):
    x=Image.open(O+n+'.webp');s.paste(x,(i%5*216,i//5*216),x)
s.save('ic.png')
