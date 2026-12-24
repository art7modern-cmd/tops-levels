from lt import *
from PIL import Image
t.serve('/home/claude/w/bayti/try',8130)
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':800},device_scale_factor=2,has_touch=False);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)[:300]));g.on('response',lambda r:E.append(r.url) if r.status>399 and 'favicon' not in r.url else None);g.goto('http://127.0.0.1:8130/index.html');g.wait_for_timeout(900)
    N=[];sh=lambda:(N.append(1),g.screenshot(path=f'r{len(N)}.png'))
    sh();g.evaluate("__act('fld')");g.wait_for_timeout(1300);sh()
    res=[]
    for k in range(5):
        x,y=195,588
        g.mouse.move(x,y);g.mouse.down();g.mouse.move(x+[60,-70,0,75,-20][k],y-[150,190,180,120,90][k],steps=6)
        if k==1:sh()
        g.mouse.up();g.wait_for_timeout(640 if k in(0,3) else 900)
        if k in(0,3):sh()
        res.append(g.evaluate("document.querySelector('#ts').textContent"));g.wait_for_timeout(1700)
    g.wait_for_timeout(600);sh();print(res);g.click('#pb');g.wait_for_timeout(500)
    g.evaluate("__act('bed')");g.wait_for_timeout(1300);sh();g.click('.sbx .go');g.wait_for_timeout(1200);sh()
    for i in range(5):g.click('.sbx .go');g.wait_for_timeout(100)
    g.wait_for_timeout(900);sh();print(g.evaluate("BYback()"));g.wait_for_timeout(400)
    g.evaluate("__S.n={rose:2,sun:1,jas:3};__act('liv')");g.wait_for_timeout(1300);sh();g.evaluate("BYback()");g.wait_for_timeout(400)
    g.evaluate("__act('bat')");g.wait_for_timeout(1300);g.click('#pa');g.wait_for_timeout(4500);sh();g.evaluate("[...document.querySelectorAll('#stg>div')].filter(e=>e.onpointerdown).forEach(e=>e.onpointerdown({preventDefault(){}}))");g.wait_for_timeout(150);print(E)
    n=len(N);o=Image.new('RGB',(400*6,810*2))
    for i in range(n):o.paste(Image.open(f'r{i+1}.png').convert('RGB').resize((390,800)),(i%6*400,i//6*810))
    o.save('r.png');print(n)
