from lt import *
from PIL import Image
t.serve('/home/claude/w/road/try',8131)
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':800},device_scale_factor=2);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)[:300]));g.goto('http://127.0.0.1:8131/index.html');g.wait_for_timeout(900)
    g.evaluate("__s.at=1;__start(1)");g.wait_for_timeout(700);g.screenshot(path='p0.png');[g.evaluate("__g().hint()") for _ in range(3)];g.wait_for_timeout(900);g.screenshot(path='p1.png');g.evaluate("(()=>{const G=__g(),w=setTimeout;G.done=()=>{};G.solve()})()");g.wait_for_timeout(700);g.screenshot(path='p2.png');print(E)
    o=Image.new('RGB',(1190,800));[o.paste(Image.open(f'p{i}.png').convert('RGB').resize((390,800)),(i*400,0)) for i in range(3)];o.save('p.png')
