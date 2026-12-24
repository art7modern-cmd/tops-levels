# نسخة التجربة لحالها (الدقيقة = ثانية، 2500 عملة)
import os,shutil
W='/home/claude/w/bayti/try';D='/home/claude/tops-levels/modules/bayti/'
s=open('/home/claude/tops-levels/source/bayti/game.html',encoding='utf8').read()
open(W+'/index.html','w',encoding='utf8').write(s.replace('url(FONTURL)','url(img/font.ttf)').replace('LS.get("byc",100)','LS.get("byc",2500)').replace('const M=6e4','const M=1e3'))
for f in os.listdir(D):shutil.copy(D+f,W+'/img/')
