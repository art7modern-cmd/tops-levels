exec(open('/home/claude/w/bayti/cut.py').read().split("cut('7cdc6fa1")[0].replace("modules/bayti/'","modules/road/'"))
cut('0d0b9203-image.jpg',['f_d0','f_d1','f_d2','f_w0','f_w1','f_w2'],3,2,190)
Image.open(U+'adb81d2e-image.jpg').convert('RGB').crop((176,178,850,848)).resize((720,720),Image.LANCZOS).save(O+'f_board.webp',quality=84,method=6)
# الأنابيب: كل القطع من نفس النهاية ليركبوا على بعض بالزبط
a=np.array(Image.open(U+'75a7f21f-image.jpg').convert('RGB')).astype(int);r,g,b=a[...,0],a[...,1],a[...,2]
m=~((np.minimum(r,b)-g>95)&(abs(r-b)<75));m=nd.binary_opening(m,iterations=1);core=nd.binary_erosion(m,iterations=2);c=a.astype(np.uint8).copy();c[m&~core&(np.minimum(r,b)-g>15)]=(22,32,72)
idx=nd.distance_transform_edt(~m,return_indices=True)[1];c=c[idx[0],idx[1]];al=cv2.GaussianBlur((m*255).astype(np.uint8),(0,0),.8);A=Image.fromarray(np.dstack([c,al]));N=256
def tile(cx,cy,R):return np.array(A.crop((cx-R,cy-R,cx+R,cy+R)).resize((N,N),Image.LANCZOS))
yy,xx=np.mgrid[0:N,0:N];cc=(N-1)/2
only=lambda t,bx:(lambda z:z)(np.array([[0]]))
# مستقيم: النص التحتاني ومقلوبه
R=188;low=np.array(A.crop((185-R,484-R,185+R,484)).resize((N,N//2),Image.LANCZOS));st=np.vstack([low[::-1],low])
el=tile(450,200,188)
# نظّف جيران الكوع
def keep(t):
    l,n=nd.label(t[...,3]>40);k=l[l.shape[0]//2:,:];ids=np.bincount(l.ravel());ids[0]=0;t=t.copy();t[...,3][l!=ids.argmax()]=0;return t
st=keep(st);el=keep(el);elT=np.transpose(el,(1,0,2));el=np.where((yy>=xx)[...,None],el,elT)
cr=keep(tile(208,807,178));dn=(yy-cc>=np.abs(xx-cc))
def fourfold(t):
    o=np.zeros_like(t)
    for k in range(4):o=np.where(np.rot90(dn,k)[...,None],np.rot90(t,k),o)
    return o
cr=fourfold(cr);sh=np.rot90(st,1);up=np.rot90(dn,2);te=np.where(up[...,None],sh,cr)
en=st.copy();en[:int(N*.44)]=0
for n,t in(('st',st),('el',el),('te',te),('cr',cr),('en',en)):
    t=t.copy();Image.fromarray(t).resize((168,168),Image.LANCZOS).save(O+'q_'+n+'.webp',quality=90,method=6)
    v=t[...,:3].astype(int);gl=(v.min(2)>188)&(v.max(2)-v.min(2)<34)&(t[...,3]>200);gl=nd.binary_dilation(nd.binary_opening(gl,iterations=1),iterations=2)
    d=nd.distance_transform_edt(gl);w=np.zeros_like(t);f=np.clip(d/11,0,1)[...,None];w[...,:3]=(np.array([38,140,214])*(1-f)+np.array([120,214,255])*f).astype(np.uint8);w[...,3]=(cv2.GaussianBlur((gl*255).astype(np.uint8),(0,0),.8))
    Image.fromarray(w).resize((168,168),Image.LANCZOS).save(O+'w_'+n+'.webp',quality=88,method=6)
wh=A.crop((705,700,990,990));w2=keep(np.array(wh));Image.fromarray(w2).resize((150,150),Image.LANCZOS).save(O+'q_wh.webp',quality=90,method=6)
