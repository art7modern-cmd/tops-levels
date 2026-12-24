import os,shutil
W='/home/claude/w/road/try';D='/home/claude/tops-levels/modules/road/';os.makedirs(W+'/img',exist_ok=True)
s=open('/home/claude/w/road/road.html',encoding='utf8').read()
open(W+'/index.html','w',encoding='utf8').write(s.replace('url(FONTURL)','url(img/font.ttf)'))
for f in os.listdir(D):shutil.copy(D+f,W+'/img/')
shutil.copy('/home/claude/w/v7/base/assets/BalooBhaijaan2-Bold.ttf',W+'/img/font.ttf')
