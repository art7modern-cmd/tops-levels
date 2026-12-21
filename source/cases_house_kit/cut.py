import cv2,numpy as np,sys
NAMES={'garden':['goal','ball','tree','bbq','swing','pond','roses','mud','gtable'],
 'kitchen':['fridge','stove','counter','dtable','tub','toilet','bsink','washer','laundry'],
 'living':['dbed','sbed','sofa','tv','rug','wardrobe','ctable','vase','lamp'],
 'clues':['vbroken','glass','steps','plate','toys','phone','keys','book','paper']}
TH={'garden':22,'living':22,'kitchen':55,'clues':55}
def key(im):
    b,g,r=[im[...,i].astype(int) for i in range(3)]
    c=np.median(np.vstack([im[:8].reshape(-1,3),im[-8:].reshape(-1,3)]),0)
    dist=np.sqrt(((im.astype(int)-c)**2).sum(2))
    cand=(dist<70).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(cand)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    big={i for i in range(1,n) if st[i][4]>3000}
    bgm=np.isin(lab,list(border|big))
    a=np.where(bgm,0,255).astype(np.uint8)
    a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    g2=np.minimum(g,np.maximum(r,b)+15)
    return np.dstack([b,g2,r]).clip(0,255).astype(np.uint8),a
for sh,names in NAMES.items():
    im=cv2.imread('sh_%s.jpg'%sh);rgb,a=key(im)
    n,lab,st,cen=cv2.connectedComponentsWithStats((a>0).astype(np.uint8))
    boxes=[list(st[i][:4]) for i in range(1,n) if st[i][4]>60]
    def d(p,q):
        dx=max(0,max(p[0],q[0])-min(p[0]+p[2],q[0]+q[2]));dy=max(0,max(p[1],q[1])-min(p[1]+p[3],q[1]+q[3]));return max(dx,dy)
    ch=True
    while ch:
        ch=False
        for i in range(len(boxes)):
            for j in range(i+1,len(boxes)):
                if d(boxes[i],boxes[j])<TH[sh]:
                    p,q=boxes[i],boxes[j];x0,y0=min(p[0],q[0]),min(p[1],q[1]);x1,y1=max(p[0]+p[2],q[0]+q[2]),max(p[1]+p[3],q[1]+q[3])
                    boxes[i]=[x0,y0,x1-x0,y1-y0];boxes.pop(j);ch=True;break
            if ch:break
    rows=sorted(boxes,key=lambda b:b[1]+b[3]/2)
    print(sh,len(boxes))
    if len(boxes)!=9: print([tuple(b) for b in boxes]);continue
    rr=[sorted(rows[k*3:k*3+3],key=lambda b:b[0]) for k in range(3)]
    flat=[b for r in rr for b in r]
    for nm,(x,y,w,h) in zip(names,flat):
        p=6;x0,y0=max(0,x-p),max(0,y-p);x1,y1=min(im.shape[1],x+w+p),min(im.shape[0],y+h+p)
        out=np.dstack([rgb[y0:y1,x0:x1],a[y0:y1,x0:x1]])
        cv2.imwrite('spr/%s.png'%nm,out)
