import os,shutil
W='/home/claude/w/road/try';D='/home/claude/tops-levels/modules/road/';os.makedirs(W+'/img',exist_ok=True)
import re
s=open('/home/claude/tops-levels/source/road/road.html',encoding='utf8').read()
s,n=re.subn(r'cs:\[\["glasses".*?\]\],play','cs:[1,2,3,4,5].map(i=>["q"+i,"","مرحلة قديمة "+i]),play',s,count=1);assert n==1
for a,b in((',cstar:()=>0',',cstar:id=>LS.get("c"+id,0)'),('play(){}','play(id){LS.set("c"+id,3);location.reload()}')):
    assert s.count(a)==1,a;s=s.replace(a,b)
open(W+'/index.html','w',encoding='utf8').write(s.replace('url(FONTURL)','url(img/font.ttf)'))
for f in os.listdir(D):shutil.copy(D+f,W+'/img/')
shutil.copy('/home/claude/w/v7/base/assets/BalooBhaijaan2-Bold.ttf',W+'/img/font.ttf')
