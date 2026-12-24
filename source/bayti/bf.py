from lt import *
from PIL import Image
t.serve('/home/claude/w/bayti/try',8130)
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':800});g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)[:300]));g.goto('http://127.0.0.1:8130/index.html');g.wait_for_timeout(800)
    g.evaluate("__act('gar')");g.wait_for_timeout(1300);bad=0
    g.evaluate("(()=>{const n=Date.now(),z=__S;z.o=6;z.p=['dai','tul','rose','sun','jas','corn'].map(f=>({f,s:0,t:0,d:2500}));__draw()})()")
    K="[...document.querySelectorAll('.pt')].map(e=>e.dataset.k+(e.querySelector('.bb')?'*':''))"
    # نقر عشوائي سريع على كل الأحواض مع بعض
    for k in range(75):
        g.evaluate("document.querySelectorAll('.pt').forEach((e,i)=>{if(e.dataset.k=='dry')setTimeout(()=>e.click(),i*110)})");g.wait_for_timeout(250)
        r=g.evaluate("['b1','b2'].map(i=>{const r=document.getElementById(i).getBoundingClientRect();return r.left>-45&&r.right<435&&r.top>0&&r.bottom<800})");bad+=r.count(False)
        if k==8:g.screenshot(path='f1.png')
        if g.evaluate("__S.p.every(p=>p.s==3)"):break
    g.wait_for_timeout(3500);print(k,g.evaluate(K),g.evaluate("__S.p.map(p=>p.s)"),'حشرات برا',bad,'مرشات عالقة',g.evaluate("document.querySelectorAll('.wc,.dr').length"));g.screenshot(path='f2.png')
    g.evaluate("BYback();__room('fld')");g.wait_for_timeout(500);out=[];sh=0
    import random
    for n in range(20):
        g.evaluate(f"__sh({random.choice([90,150,200,300,384,470,560,618,690])},{random.choice([160,215,260,350,440])})")
        for w in(300,300,250,400):
            g.wait_for_timeout(w);q=g.evaluate("(()=>{const e=[...document.querySelectorAll('#stg>div')].find(e=>e.innerHTML.includes('bc')),r=e.getBoundingClientRect();return[Math.round(r.left+r.width/2),Math.round(r.top+r.height/2),+getComputedStyle(e).opacity,ts.textContent]})()")
            if not(0<q[0]<390 and 0<q[1]<800) or (q[2]<.9 and 'خارج' not in q[3]):out.append([n,w,q])
        if n in(2,5):g.screenshot(path=f'f{3+(n==5)}.png')
        g.wait_for_timeout(1100)
        if g.query_selector('#sh.on'):g.click('#pa');g.wait_for_timeout(300)
    print('طابة ضايعة',out,E);o=Image.new('RGB',(1590,800))
    for i in range(4):o.paste(Image.open(f'f{i+1}.png').convert('RGB'),(i*400,0))
    o.save('f.png')
