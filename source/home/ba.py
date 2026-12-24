import sys
from lt import *
from PIL import Image
J=open('home2.js').read()
with sync_playwright() as p:
    b=p.chromium.launch();c,g,E=page(b,'ar',8107);v=g.viewport_size;o=[]
    for k in(0,1):
        if k:g.evaluate(J);g.wait_for_timeout(2200)
        g.set_viewport_size({'width':v['width'],'height':g.evaluate("home.scrollHeight")+10});g.wait_for_timeout(700)
        g.evaluate("go('home')");g.screenshot(path=f'ba{k}.png');o.append(Image.open(f'ba{k}.png').convert('RGB'));g.set_viewport_size(v)
    print(E);n=c.new_page();import base64
    d=[base64.b64encode(open(f'ba{k}.png','rb').read()).decode() for k in(0,1)]
    n.set_viewport_size({'width':880,'height':1000})
    n.set_content('<body style="margin:0;background:#14234A;color:#fff;font:800 30px sans-serif;text-align:center;display:flex;gap:20px;padding:14px 20px 20px;box-sizing:border-box;align-items:flex-start;width:880px" dir=rtl>'+''.join(f'<div style="flex:1"><div style="padding:4px 0 12px;color:{q}">{t}</div><img style="width:100%;border-radius:18px" src="data:image/png;base64,{x}"></div>' for t,x,q in(('قبل',d[0],'#BFC9EA'),('بعد',d[1],'#FFC928')))+'</body>')
    n.wait_for_timeout(500);n.screenshot(path='home_before_after.png',full_page=True)
