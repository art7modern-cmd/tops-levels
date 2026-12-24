from lt import *
from PIL import Image
t.serve('/home/claude/w/road/try',8131)
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':800},device_scale_factor=2);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)[:300]));g.goto('http://127.0.0.1:8131/index.html');g.wait_for_timeout(1000);g.screenshot(path='s0.png')
    g.evaluate("__s.at=26;__s.mp=3;for(let i=1;i<26;i++)__s.st[i]=1+i%3;__map()");g.wait_for_timeout(900);g.screenshot(path='s1.png');g.evaluate("mv.scrollTop+=620");g.wait_for_timeout(500);g.screenshot(path='s2.png');g.evaluate("mv.scrollTop=0");g.wait_for_timeout(500);g.screenshot(path='s3.png');print(E)
    o=Image.new('RGB',(1590,800))
    for i in range(4):o.paste(Image.open(f's{i}.png').convert('RGB').resize((390,800)),(i*400,0))
    o.save('s.png')
