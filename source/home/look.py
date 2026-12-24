import sys
from lt import *
from PIL import Image
J=open('home2.js').read()
with sync_playwright() as p:
    b=p.chromium.launch();ims=[]
    for l,port in(('ar',8107),('de',8107),('ar',8102)):
        c,g,E=page(b,l,port);g.evaluate(J);g.wait_for_timeout(2200)
        g.evaluate("(()=>{const h=document.querySelector('#home');h.scrollTop=0})()")
        H=g.evaluate("home.scrollHeight");v=g.viewport_size;g.set_viewport_size({'width':v['width'],'height':H+20});g.wait_for_timeout(700);f=f'lk_{l}{port}.png';g.screenshot(path=f);ims.append(Image.open(f).convert('RGB'))
        g.set_viewport_size(v);g.evaluate("document.querySelectorAll('#hGrid .game')[1].click()");g.wait_for_timeout(500);s=g.evaluate("curScr");g.evaluate("go('home')");print(l,port,H,s,g.evaluate("hGo.innerText"),E);g.evaluate("hGo.click()");print(g.evaluate("curScr"));c.close()
    h=1500;ims=[x.resize((x.width*h//x.height,h)) for x in ims];o=Image.new('RGB',(sum(x.width for x in ims)+20,h));X=0
    for x in ims:o.paste(x,(X,0));X+=x.width+10
    o.save('lk.png')
