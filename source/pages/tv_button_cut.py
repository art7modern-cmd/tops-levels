# زر «العب مع العائلة» من رسمة أحمد ← window.TVBTN بـ patch.js (قبل رقعة ١٩)
import sys,io,base64,re,os
import numpy as np
from PIL import Image
from scipy import ndimage as N
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float);r,g,b=a[...,0],a[...,1],a[...,2];k=g-np.maximum(r,b)
l,n=N.label((k>45)&(g>120));keep=np.unique(l[k>190]);sz=N.sum(np.ones_like(k),l,range(n+1));bg=np.isin(l,[i for i in keep if i and sz[i]>400])
fg=~bg;l,n=N.label(fg);sz=N.sum(fg,l,range(n+1));fg&=~np.isin(l,[i for i in range(1,n+1) if sz[i]<200])
al=np.clip(N.gaussian_filter(N.binary_erosion(fg,iterations=1).astype(float),.8),0,1);ed=N.binary_dilation(~fg,iterations=12)
c=a.copy();c[...,1]=np.where(ed,np.minimum(g,np.maximum(r,b)*1.0),g)
i=Image.fromarray(np.dstack([c,al*255]).clip(0,255).astype('uint8'),'RGBA');i=i.crop(i.getchannel('A').point(lambda v:255*(v>20)).getbbox());i.thumbnail((400,400),Image.LANCZOS)
t=io.BytesIO();i.save(t,'WEBP',quality=84,method=6);d=t.getvalue();print(i.size,len(d)//1024,'KB');i.save('/tmp/tvb.png')
f=os.path.dirname(os.path.abspath(__file__))+'/../../patch.js';s=open(f,encoding='utf8').read();s=re.sub(r'/\* TVBTN[^\n]*\nwindow\.TVBTN="[^"]*";\n\n','',s)
m='/* رقعة ١٩:';assert s.count(m)==1
open(f,'w',encoding='utf8').write(s.replace(m,'/* TVBTN: رسمة زر «العب مع العائلة» (source/pages/tv_button_cut.py) للرقعتين ١٩ و٢٢ */\nwindow.TVBTN="data:image/webp;base64,'+base64.b64encode(d).decode()+'";\n\n'+m))
