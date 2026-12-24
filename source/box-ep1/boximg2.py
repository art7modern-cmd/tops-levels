import re,numpy as np
src=open('/home/claude/w/boximg.py').read().split("k=key(L('2f4b46eb'))")[0];exec(src)
from PIL import ImageDraw,ImageFilter
k=key(L('800787fb'))
for n,b,w in [('musicbox',(20,85,372,370),460),('diary',(400,80,760,385),460),('bigkey',(30,500,350,875),420),('car1',(395,560,765,815),420),('car0',(395,1020,765,1300),420)]:crop(k,b,n,w)
L('b257ce9b').resize((900,1612),Image.LANCZOS).save(O+'bedroom.webp',quality=82)
p=Image.open(O+'photo.webp').convert('RGBA');W,H=p.size;m=Image.new('L',(W,H),255);d=ImageDraw.Draw(m);rng=np.random.default_rng(3)
pts=[(W*.52+W*.125*(1+rng.uniform(-.16,.2))*np.cos(t),H*.562+W*.15*(1+rng.uniform(-.16,.2))*np.sin(t)) for t in np.linspace(0,6.28,30)[:-1]]
e=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(e).polygon([(W*.52+(x-W*.52)*1.09,H*.562+(y-H*.562)*1.09) for x,y in pts],fill=(245,232,205,255));p.alpha_composite(e);d.polygon(pts,fill=0);p.putalpha(m);p.save(O+'photo2.webp',quality=82)
