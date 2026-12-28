import cv2,numpy as np
from PIL import Image
from scipy import ndimage as nd
O='/home/claude/tops-levels/modules/arcade/';U='/mnt/user-data/uploads/'
def cut(f,names,cols,rows,H):
    a=np.array(Image.open(U+f).convert('RGB')).astype(int);h,w=a.shape[:2];r,g,b=a[...,0],a[...,1],a[...,2]
    k=~((np.minimum(r,b)-g>105)&(abs(r-b)<70))
    lab,n=nd.label(k,np.ones((3,3)));cy=nd.center_of_mass(k,lab,range(1,n+1));sz=nd.sum(k,lab,range(1,n+1));cell={}
    for i,(c,s) in enumerate(zip(cy,sz)):
        if s>40:cell.setdefault(int(c[0]*rows//h)*cols+int(c[1]*cols//w),[]).append((s,i+1))
    for i,nm in enumerate(names):
        if not nm:continue
        L=[max(cell[i])[1]] if nm=='boom' else [x[1] for x in cell[i]]
        m=np.isin(lab,L);core=nd.binary_erosion(m,iterations=2);core=np.where(core.any(),core,m)
        ok=m&(core|(np.minimum(r,b)-g<25));idx=nd.distance_transform_edt(~ok,return_indices=True)[1]
        c=a.astype(np.uint8)[idx[0],idx[1]]
        al=cv2.GaussianBlur((nd.binary_erosion(m)*255).astype(np.uint8),(0,0),.8);im=Image.fromarray(np.dstack([c,al]));im=im.crop(im.getchannel('A').getbbox())
        q=min(1,H/im.height);im=im.resize((round(im.width*q),round(im.height*q)),Image.LANCZOS);im.save(O+nm+'.webp',quality=88,method=6);print(nm,im.size)
cut('5f9828b0-image.jpg',['b0','b1','b2','b3','b4','b5'],3,2,330)
cut('128b21ca-image.jpg',['coin','gem','star','egg','candy','gift'],3,3,170)
cut('6d2b3b22-image.jpg',['gold','ice','boom','splat'],2,2,330)
Image.open(U+'3bae2e2f-image.jpg').convert('RGB').save(O+'park.webp',quality=82,method=6)
cut('9b3ea41a-image.jpg',['p0','p1','p2','p3'],2,2,300)
cut('43e7b3e1-image.jpg',['screen','rocket','stars','rock'],2,2,300)
Image.open(U+'2be4e862-image.jpg').convert('RGB').save(O+'space.webp',quality=84,method=6)
