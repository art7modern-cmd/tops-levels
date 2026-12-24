exec(open('/home/claude/w/bayti/cut.py').read().split("cut('7cdc6fa1")[0].replace("modules/bayti/'","modules/road/'"))
cut('bfc65547-image.jpg',['i_key','i_bag','i_bird','i_ball','i_ball2','i_letter'],3,2,330)
cut('5b285670-image.jpg',['a_map'],1,1,760)
for f,n in(('c1a152fd','a_cover'),('e1301195','a_taps'),('72c233dd','a_open'),('4e0f2906','a_wall'),('c5396454','a_court')):Image.open(U+f+'-image.jpg').convert('RGB').save(O+n+'.webp',quality=82,method=6)
Image.open(U+'817de63f-image.jpg').convert('RGB').resize((880,880),Image.LANCZOS).save(O+'a_mos.webp',quality=82,method=6)
Image.open('/home/claude/w/bayti/house_src.jpg').crop((805,0,1805,1438)).resize((860,1237),Image.LANCZOS).save(O+'h_in.webp',quality=80,method=6)
# المفتاح نصّين بكسر متعرّج
k=Image.open(O+'i_key.webp').convert('RGBA');a=np.array(k);h,w=a.shape[:2];x0=int(w*.6);yy=np.arange(h);z=x0+np.round(8*np.abs(((yy/9)%2)-1)*2-8).astype(int);X=np.arange(w)[None,:]
L=a.copy();L[...,3]=np.where(X<z[:,None],a[...,3],0);Rr=a.copy();Rr[...,3]=np.where(X>=z[:,None],a[...,3],0)
for n,q in(('i_k1',L),('i_k2',Rr)):
    im=Image.fromarray(q);im=im.crop(im.getchannel('A').getbbox());im.save(O+n+'.webp',quality=90);print(n,im.size)
import shutil
shutil.copy('/home/claude/w/v7/base/assets/av_jiddo.webp',O+'jd.webp')
