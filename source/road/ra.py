import sys,lt
from lt import *
CF=open(R+'config.json',encoding='utf8').read();i=CF.index('"id": "road"');j=CF.index('"state": "',i)+10;CF=CF[:j]+'open'+CF[CF.index('"',j):]
h0=lt.h
def h(r):
    if 'main/config.json' in r.request.url:return r.fulfill(body=CF,headers={'Access-Control-Allow-Origin':'*'})
    return h0(r)
lt.h=h
with sync_playwright() as p:
    b=p.chromium.launch()
    for l,port in(('ar',8107),('de',8107),('ar',8102)):
        c,g,E=page(b,l,port);g.wait_for_timeout(1000);B=[];g.on('response',lambda r:B.append(r.url[-50:]) if r.status>=400 else None);r=[]
        F=lambda:[x for x in g.frames if x!=g.main_frame and x.evaluate("!!window.__tap")][0]
        g.evaluate("document.querySelector('.g4.hero').click()");g.wait_for_timeout(2000);f=F();r.append(f.evaluate("[__s.at,document.querySelector('#sh.on')&&document.querySelector('#sb h2').textContent]"));g.screenshot(path=f'ra_{l}{port}.png')
        bad="[...document.images].filter(i=>i.complete&&!i.naturalWidth).map(i=>i.src.slice(-30))"
        if f.query_selector('#sh.on'):f.evaluate("document.querySelector('#a').click()");g.wait_for_timeout(3300);r.append(f.evaluate("[__s.at,__s.mp]"))
        f.evaluate("__in(0)");g.wait_for_timeout(400);g.screenshot(path='ra_in.png') if l=='de' else None;r+=f.evaluate(bad)
        f.evaluate("setTimeout(()=>{document.querySelectorAll('.pin')[1].click();document.querySelector('#a').click()},0)");g.wait_for_timeout(1200);r.append(g.evaluate("curScr+' '+C.c.id+' '+!!document.getElementById('rdWrap')"))
        g.evaluate("caseWin('x')");g.wait_for_timeout(2300);r.append(g.evaluate("[...document.querySelectorAll('#mc button')].map(x=>x.textContent)"));g.evaluate("[...document.querySelectorAll('#mc button')].pop().click()");g.wait_for_timeout(1800);f=F();r.append(f.evaluate("document.querySelector('.scr.on').id"))
        g.evaluate("goBack()") if r[-1]=='in' else 0;f.evaluate("__s.at=Math.max(1,__s.at);__s.seen.cover=1;__in(1)");g.wait_for_timeout(300)
        for i in range(5):
            f.evaluate("i=>__start(i)",i);g.wait_for_timeout(500);r+=f.evaluate(bad)
            if l=='de' and i in(1,4):g.screenshot(path=f'ra_s{i}.png')
        c0=g.evaluate("[players[cur].coins,players[cur].stars]");f.evaluate("__start(0);__g().solve()");g.wait_for_timeout(1900);r+=[c0,g.evaluate("[players[cur].coins,players[cur].stars]")]
        for _ in range(5):
            if g.evaluate("curScr")=='home':break
            g.evaluate("goBack()");g.wait_for_timeout(500)
        r.append(g.evaluate("curScr+!!document.getElementById('rdWrap')"));print(l,port,r,E,B);c.close()
