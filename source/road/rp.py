from lt import *
from PIL import Image
t.serve('/home/claude/w/road/try',8131)
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':800},device_scale_factor=2);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)[:300]));g.on('response',lambda r:E.append(r.url) if r.status>399 and 'favicon' not in r.url else None)
    g.goto('http://127.0.0.1:8131/index.html');g.wait_for_timeout(1200);N=[];sh=lambda:(N.append(1),g.screenshot(path=f'z{len(N)}.png'));w=g.wait_for_timeout
    sh();g.evaluate("__in(0)");w(500);sh();g.evaluate("RDback()");g.evaluate("__s.at=1;__s.mp=1;__map(0)");w(3200);sh();g.evaluate("__tap(1)");w(600);sh();g.click('.cvb button');w(500);sh();g.click('#a');w(800);sh();print('1')
    g.evaluate("__start(0)");w(500);sh();g.evaluate("__g().hint()");w(900);sh();g.evaluate("__g().solve()");w(1500);sh();g.evaluate("__g().hint()");w(300);g.evaluate("__g().solve()");w(1700);g.click('#a');w(700);sh();print('2')
    g.evaluate("__start(1)");w(400);g.evaluate("__g().solve()");w(1300);sh()
    X=[159,307,463,611]
    def at(x,y):return g.evaluate("([x,y])=>{const r=document.querySelector('#pzs .stg').getBoundingClientRect(),k=r.width/768;return[r.left+x*k,r.top+y*k]}",[x,y])
    for i in(1,3,0,2):g.mouse.click(*at(X[i],745));w(250)
    w(1700);sh();g.mouse.click(*at(375,980));w(900);sh();w(2600);print('win2',g.evaluate("JSON.stringify(__s.st)"));g.click('#a');w(500)
    g.evaluate("__start(2)");w(700);sh();g.evaluate("__g().hint()");w(1000);sh();g.mouse.move(150,300);w(100);g.mouse.move(*at(300,628));w(1100);sh();g.evaluate("__g().solve()");w(1900);g.click('#inv button');w(200);sh();g.mouse.click(*at(145,310));w(3400);sh();w(2600);print(g.evaluate("JSON.stringify(__s.st)"));g.click('#a');w(500)
    g.evaluate("__start(3)");w(1700)
    for k in range(60):
        q=g.evaluate("__g()&&__g().jar?__g().jar():null")
        if g.query_selector('#sh.on'):break
        if q and not q[0] and q[1] is not None:g.mouse.click(*at(q[2][q[1]],970));w(150)
        else:w(500)
        if k==12:sh()
    print('4',g.evaluate("JSON.stringify(__s.st)"));w(300);g.click('#a');w(500)
    g.evaluate("__start(4)");w(600);g.click('#inv button >> nth=0');g.click('#inv button >> nth=1');w(300);sh();g.click('#inv button');g.mouse.click(*at(384,632));w(2600);sh();g.mouse.click(*at(318,1010));w(300)
    g.evaluate("rg.value=__g().rx-14;rg.oninput()");w(200);sh();g.evaluate("rg.value=__g().rx;rg.oninput()");w(200);g.click('#a');w(300);g.mouse.click(*at(388,690));w(400);sh();g.evaluate("__g().code()");w(2300);sh();w(2200);sh();g.click('#a');w(900);sh();g.click('#a');w(3500);sh()
    print(g.evaluate("JSON.stringify(__s)"),E);n=len(N);o=Image.new('RGB',(330*8,680*((n+7)//8)))
    for i in range(n):o.paste(Image.open(f'z{i+1}.png').convert('RGB').resize((322,660)),(i%8*330,i//8*680))
    o.save('z.png');print(n)
