# رسمات «أوجد المختلف»: بيقصّ 4 صور أحمد (4x3، كل عمودين زوج) لـ modules/odd.js. الأزواج مطابقة بالمكان والحجم. python3 cut.py 1.jpg 2.jpg 3.jpg 4.jpg
import sys,io,base64,json,os
import numpy as np
from PIL import Image
from scipy import ndimage as N
NM=[['donut','ice','cup','lolly','cake','juice'],['straw','melon','pine','cherry','avo','orange'],['fish','bug','peng','cat','octo','owl'],['gift','chest','ball','rocket','clock','crown']]
Z=208;D=os.path.dirname(os.path.abspath(__file__));out={}
for s,f in enumerate(sys.argv[1:5]):
    a=np.asarray(Image.open(f).convert('RGB')).astype(float);r,g,b=a[...,0],a[...,1],a[...,2];mg=s==1
    key=(np.minimum(r,b)-g) if mg else (g-np.maximum(r,b))
    hard=key>95
    if mg:soft=hard
    else:soft=hard|((g>170)&(g>=r-12)&(b<150)) # الوهج الأصفر حول النجمة والشمعة
    lb,n=N.label(soft);keep=np.unique(lb[hard&(key>150)]);bg=np.isin(lb,keep[keep>0])
    # الوهج: بس يلي موصول بالخلفية
    fg=~bg;lab,n=N.label(fg);ar=N.sum(fg,lab,range(1,n+1));bg|=np.isin(lab,[i+1 for i in range(n) if ar[i]<60]);fg=~bg
    al=np.clip((N.gaussian_filter(N.binary_erosion(fg,iterations=1).astype(float),.8)),0,1)
    ed=N.binary_dilation(bg,iterations=4);c=a.copy()
    if mg:
        m=np.clip(np.minimum(r,b)-g,0,None)*ed;c[...,0]-=m;c[...,2]-=m
    else:c[...,1]=np.where(ed,np.minimum(g,np.maximum(r,b)),g)
    im=np.dstack([c,al*255])
    lab,n=N.label(fg);bx=N.find_objects(lab);ar=N.sum(fg,lab,range(1,n+1));B=[i for i in range(n) if ar[i]>9000]
    cy=lambda i:(bx[i][0].start+bx[i][0].stop)/2
    cx=lambda i:(bx[i][1].start+bx[i][1].stop)/2
    B.sort(key=cy);assert len(B)==12,(f,len(B));B=sum([sorted(B[k:k+4],key=cx) for k in(0,4,8)],[])
    def cell(j):
        S=[B[j]]+[i for i in range(n) if i not in B and min(range(12),key=lambda k:(cx(i)-cx(B[k]))**2+(cy(i)-cy(B[k]))**2)==j]
        m=N.binary_dilation(np.isin(lab,[i+1 for i in S]),iterations=2);o=im.copy();o[...,3]*=m
        y=[bx[i][0] for i in S];x=[bx[i][1] for i in S];x0=int(cx(B[j]))-190;y0=int(cy(B[j]))-230
        o=np.pad(o,((300,300),(300,300),(0,0)));return o[y0+300:y0+760,x0+300:x0+680]
    for p in range(6):
        q,w=cell(p*2),cell(p*2+1);G=lambda o:(o[...,:3].mean(2)/255+.3)*o[...,3]/255
        F=np.fft.ifft2(np.fft.fft2(G(q))*np.conj(np.fft.fft2(G(w)))).real;dy,dx=np.unravel_index(F.argmax(),F.shape);H,W=F.shape
        dy-=H*(dy>H//2);dx-=W*(dx>W//2);w=np.roll(w,(dy,dx),(0,1))
        u=(q[...,3]>20)|(w[...,3]>20);ys,xs=np.where(u);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;L=max(y1-y0,x1-x0)+4;R=[]
        for o in(q,w):
            i=Image.fromarray(o[y0:y1,x0:x1].clip(0,255).astype('uint8'),'RGBA');k=Image.new('RGBA',(L,L));k.paste(i,((L-i.width)//2,(L-i.height)//2))
            t=io.BytesIO();k.convert('RGBa').resize((Z,Z),Image.LANCZOS).convert('RGBA').save(t,'WEBP',quality=82,method=6);R.append(t.getvalue())
        out[NM[s][p]]=R
        for z,x in enumerate(R):open(f'{D}/{NM[s][p]}{z}.webp','wb').write(x)
E1=['ice','lolly','cherry','orange','ball','rocket','gift','chest','straw','pine','donut'];E2=['cup','cake','juice','melon','avo','peng','octo','owl','crown'];E3=['bug','fish','cat','clock']
u=lambda x:'data:image/webp;base64,'+base64.b64encode(x).decode()
js='/* رسمات «أوجد المختلف» من source/odd/cut.py: ثلاث درجات صعوبة، كل زوج [عادي، مختلف] */\nwindow.ODDI='+json.dumps([[[u(x) for x in out[n]] for n in T] for T in(E1,E2,E3)])+';\n'
open(D+'/../../modules/odd.js','w').write(js);print(len(js)//1024,'KB')
m=Image.new('RGB',(12*110,4*112),'#fff')
for i,n in enumerate(sum(NM,[])):
    for z in(0,1):
        t=Image.open(io.BytesIO(out[n][z])).resize((108,108));m.paste(t,((i%6*2+z)*110,i//6*112),t)
m.save('/tmp/odd.png')
