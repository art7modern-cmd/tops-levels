from wheel import *
W2,H2=1920,1080
b=cv2.GaussianBlur(load("ship"),(0,0),2); fr=cam_frame(b,688,420,1240); fr=cv2.convertScaleAbs(fr,alpha=1.05)
g=np.zeros((H,W),np.float32); yy,xx=np.mgrid[0:H,0:W]; vg=np.clip(1.15-((xx-960)/1500)**2-((yy-600)/1100)**2,.45,1)[...,None]; fr=(fr*vg).astype(np.uint8)
def out(n,h,flip=False,folder=None):
    im=(png(n) if not folder else Image.open(folder).convert("RGBA")); im=im.crop(im.getbbox()); 
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    im=im.resize((int(im.width*h/im.height),h),Image.LANCZOS); p=26; c=Image.new("RGBA",(im.width+2*p,im.height+2*p),(0,0,0,0)); c.alpha_composite(im,(p,p)); a=np.array(c.getchannel("A")); d=cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))); o=Image.new("RGBA",c.size,(255,255,255,255)); o.putalpha(Image.fromarray(d)); o.alpha_composite(c); return npa(with_shadow(o,10,14,.45,30))
def put(s,x,y,r=0): blit(fr,s,x,y,1,1,rot=r)
put(out("saeed",800),205,780); put(out("salem",780),500,800); put(out("doc_in",830),1430,770); 
th=png("thief"); A_=np.array(th); dk=((A_[...,:3].max(2)<105)&(A_[...,3]>120)).astype(np.uint8); cv2.circle(dk,(686,275),106,1,-1); cv2.circle(dk,(802,213),27,1,-1)
n_,lb,st,_=cv2.connectedComponentsWithStats(dk); dk=(lb==1+st[1:,4].argmax()).astype(np.uint8); dk=cv2.morphologyEx(dk,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); dk=cv2.GaussianBlur(cv2.dilate(dk,np.ones((3,3),np.uint8))*255,(0,0),1); A_[...,3]=np.minimum(A_[...,3],dk); th=Image.fromarray(A_); th=th.crop(th.getchannel("A").point(lambda v:255 if v>40 else 0).getbbox()); th.save("/tmp/th.png"); put(out(None,690,False,"/tmp/th.png"),975,715)
put(out(None,860,True,K+"tops/T29.png"),1735,800)
# red banner with the title
q=2;im=Image.new("RGBA",(1860*q,270*q),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((6*q,6*q,1854*q,264*q),radius=44*q,fill=(222,22,34,255),outline=(255,255,255,255),width=11*q);d.text((930*q,128*q),"اهربْ من السفينة!",font=font(218*q),fill=(255,255,255,255),anchor="mm",stroke_width=9*q,stroke_fill=(90,0,10,255));blit(fr,npa(with_shadow(im.resize((1860,270),Image.LANCZOS),0,12,.5,30)),W/2,160,1)
im=Image.new("RGBA",(760*q,160*q),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((5*q,5*q,755*q,155*q),radius=36*q,fill=(255,214,40,255),outline=(22,36,84,255),width=9*q);d.text((380*q,76*q),"مَن السارق؟",font=font(128*q),fill=(22,36,84,255),anchor="mm");blit(fr,npa(with_shadow(im.resize((760,160),Image.LANCZOS),0,8,.4,20)),W/2,990,1,1,rot=2)
for x,y in((205,345),(500,372),(1430,320)): blit(fr,npa(fancy("؟",170)),x+105,y+30,1,1,rot=8)
cv2.imwrite("out/Ship_Thumbnail.jpg",cv2.cvtColor(cv2.resize(fr,(1280,720),interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,93])
