import numpy as np
from PIL import Image
from scipy import ndimage as nd
a=np.asarray(Image.open('/mnt/user-data/uploads/a36b7597-image.jpg').convert('RGB')).astype(float)
mn=a.min(2);sat=a.max(2)-mn
neutral=(sat<np.where(mn>200,9,26))&(mn>95)
lab,n=nd.label(neutral);b=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0};bg=np.isin(lab,list(b))
sz=nd.sum(neutral,lab,range(n+1));mx=nd.maximum(mn,lab,range(n+1));cy=nd.center_of_mass(neutral,lab,range(1,n+1))
for k in range(1,n+1):
    if k in b or sz[k]<60 or mx[k]<246:continue
    y,x=cy[k-1];print(k,int(sz[k]),int(x),int(y))
    if x<200 and y>650 or x>770 and y<200:bg|=lab==k
al=np.ones(mn.shape);sh=np.clip((250-a.mean(2))/250,0,1);sh[sh<.02]=0
al[bg]=sh[bg];rgb=a.copy();rgb[bg]=0
e=nd.binary_dilation(bg,iterations=2)&~bg&(mn>60)
w=np.clip((mn-60)/195,0,1);al[e]=np.clip(1-w[e]*.95,.05,1);rgb[e]=np.clip((a[e]-255*(1-al[e])[:,None])/al[e][:,None],0,255)
o=Image.fromarray(np.dstack([rgb,al*255]).astype('uint8'),'RGBA');o=o.crop(o.getbbox());o.thumbnail((560,560),Image.LANCZOS)
o.save('/home/claude/tops-levels/android/app/src/main/assets/logo_en.webp',quality=90)
W=Image.new('RGB',(570,530),(70,170,240));W.paste(o,(5,5),o);W.save('/tmp/a.png')
