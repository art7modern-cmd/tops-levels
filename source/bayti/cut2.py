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
cut('21125e25-image.jpg',['k0','k1','k2','k3'],2,2,430)
cut('8a33a96a-image.jpg'.replace('8a33','8a33'),['t0','t1','',''],2,2,470)
for f,n in(('928cf2ec','liv'),('794779b1','bed_r'),('129c3b59','bat'),('ff4df560','fld')):
    ImageOps.exif_transpose(Image.open(U+f+'-image.jpg')).convert('RGB').save(O+n+'.webp',quality=84,method=6)
