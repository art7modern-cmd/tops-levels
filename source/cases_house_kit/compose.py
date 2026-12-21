import cv2,numpy as np
sh=cv2.imread('shell.jpg')
def spr(n): return cv2.imread('spr/%s.png'%n,cv2.IMREAD_UNCHANGED)
def put(img,n,cx,cy,h=None,w=None,rot=0,shadow=True):
    s=spr(n)
    if rot: s=np.ascontiguousarray(np.rot90(s,rot))
    if h: sc=h/s.shape[0]
    else: sc=w/s.shape[1]
    s=cv2.resize(s,(max(2,int(s.shape[1]*sc)),max(2,int(s.shape[0]*sc))),interpolation=cv2.INTER_AREA)
    hh,ww=s.shape[:2];x0,y0=int(cx-ww/2),int(cy-hh/2)
    a=s[...,3:].astype(np.float32)/255
    if shadow:
        sa=cv2.GaussianBlur(a[...,0],(0,0),5)*0.35
        X0,Y0=x0+5,y0+7;roi=img[Y0:Y0+hh,X0:X0+ww];sa=sa[:roi.shape[0],:roi.shape[1],None]
        roi[:]=(roi*(1-sa)).astype(np.uint8)
    roi=img[y0:y0+hh,x0:x0+ww];a=a[:roi.shape[0],:roi.shape[1]]
    roi[:]=(roi*(1-a)+s[:roi.shape[0],:roi.shape[1],:3]*a).astype(np.uint8)
im=sh.copy()
# bedroom (TL)
put(im,'dbed',205,225,h=165); put(im,'wardrobe',355,200,h=120); put(im,'lamp',290,160,h=48)
# bathroom (TM)
put(im,'tub',440,205,h=150); put(im,'toilet',560,150,h=62); put(im,'bsink',560,262,h=62)
# kitchen (TR)
put(im,'counter',690,170,w=150); put(im,'fridge',790,185,h=80); put(im,'stove',790,300,h=78); put(im,'dtable',640,315,h=92)
# kids (BL)
put(im,'sbed',172,485,h=120); put(im,'sbed',172,630,h=120); put(im,'toys',320,655,h=55); put(im,'ball',318,455,h=32)
# salon (BR)
put(im,'rug',665,560,h=170,rot=1,shadow=False); put(im,'tv',670,440,w=150); put(im,'sofa',675,668,w=175); put(im,'ctable',560,560,w=62,rot=1); put(im,'lamp',800,450,h=50)
# garden
put(im,'goal',562,937,w=88,rot=1); put(im,'goal',800,937,w=88,rot=3); put(im,'ball',715,905,h=26)
put(im,'tree',175,915,h=150); put(im,'bbq',330,1010,h=62); put(im,'mud',650,1068,h=45); put(im,'gtable',150,1050,w=110)
pad=112; sq=cv2.copyMakeBorder(im,0,0,pad,pad,cv2.BORDER_REPLICATE)
sq=cv2.GaussianBlur(sq,(1,1),0)
# soften padded edge zones
for x0 in (0,sq.shape[1]-pad):
    reg=sq[:,x0:x0+pad]; sq[:,x0:x0+pad]=cv2.addWeighted(cv2.blur(reg,(25,25)),0.7,np.full_like(reg,(70,170,95)),0.3,0)
cv2.imwrite('house_full.jpg',sq,[cv2.IMWRITE_JPEG_QUALITY,90])
out=cv2.resize(sq,(1000,1000),interpolation=cv2.INTER_AREA)
cv2.imwrite('house.webp',out,[cv2.IMWRITE_WEBP_QUALITY,82])
for n in ['plate','toys','book','vbroken','ball']:
    s=spr(n); sc=220/max(s.shape[:2]); s=cv2.resize(s,(int(s.shape[1]*sc),int(s.shape[0]*sc)),interpolation=cv2.INTER_AREA)
    cv2.imwrite('k_%s.webp'%n,s,[cv2.IMWRITE_WEBP_QUALITY,85])
print('ok')
