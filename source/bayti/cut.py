import cv2,numpy as np
from PIL import Image,ImageOps
from scipy import ndimage as nd
O='/home/claude/tops-levels/modules/bayti/';U='/mnt/user-data/uploads/'
import os;os.makedirs(O,exist_ok=True)
def cut(f,names,cols,rows,H):
    a=np.array(ImageOps.exif_transpose(Image.open(U+f)).convert('RGB')).astype(int);h,w=a.shape[:2];r,g,b=a[...,0],a[...,1],a[...,2]
    mag=(np.minimum(r,b)-g>95)&(abs(r-b)<75);k=~mag
    k=nd.binary_opening(k,iterations=1)
    lab,n=nd.label(k,np.ones((3,3)));cy=nd.center_of_mass(k,lab,range(1,n+1));sz=nd.sum(k,lab,range(1,n+1))
    cell={}
    for i,(c,s) in enumerate(zip(cy,sz)):
        if s>60:cell.setdefault(int(c[0]*rows//h)*cols+int(c[1]*cols//w),[]).append(i+1)
    for i,nm in enumerate(names):
        if not nm:continue
        m=np.isin(lab,cell[i]);core=nd.binary_erosion(m,iterations=2);c=a.astype(np.uint8).copy()
        sp=m&~core&(np.minimum(r,b)-g>15);c[sp]=(22,32,72)
        # ازرق/زهري داخلي من تنعيم الحافة
        idx=nd.distance_transform_edt(~m,return_indices=True)[1];c=c[idx[0],idx[1]]
        al=cv2.GaussianBlur((m*255).astype(np.uint8),(0,0),.8);im=Image.fromarray(np.dstack([c,al]));im=im.crop(im.getchannel('A').getbbox())
        q=min(1,H/im.height);im=im.resize((round(im.width*q),round(im.height*q)),Image.LANCZOS);im.save(O+nm+'.webp',quality=88,method=6);print(nm,im.size)
cut('7cdc6fa1-image.jpg',['bed','can','seeds','basket','','bee','','fly',''],3,3,230)
cut('67d219a1-image.jpg',['jas','rose','sun','tul','dai','corn'],3,2,400)
cut('6215b6c6-image.jpg',['s1','s2','s3','s4'],2,2,400)
h=Image.open('/home/claude/w/bayti/house_src.jpg');h.resize((2200,1228),Image.LANCZOS).save(O+'house.webp',quality=80,method=6)
Image.open(U+'7a59935d-image.jpg').convert('RGB').save(O+'garden.webp',quality=84,method=6)
h.crop((700,60,1940,680)).resize((760,380),Image.LANCZOS).save(O+'banner.webp',quality=80,method=6)
