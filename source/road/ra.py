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
        g.evaluate("document.querySelector('.g4.hero').click()");g.wait_for_timeout(1800);f=F();r.append(f.evaluate("[__s.at,document.querySelectorAll('.nd').length]"));g.screenshot(path=f'ra_{l}{port}.png')
        f.evaluate("__tap(0);document.querySelector('#a').click()");g.wait_for_timeout(300);f.evaluate("__s.at=1;__map();__tap(1);document.querySelector('#a').click()");g.wait_for_timeout(900);r.append(g.evaluate("curScr+' '+C.c.id+' '+!!document.getElementById('rdWrap')"))
        g.evaluate("caseWin('x')");g.wait_for_timeout(2300);r.append(g.evaluate("[...document.querySelectorAll('#mc button')].map(x=>x.textContent)"));g.evaluate("[...document.querySelectorAll('#mc button')].pop().click()");g.wait_for_timeout(1800);f=F();r.append(f.evaluate("__s.at"))
        c0=g.evaluate("[players[cur].coins,players[cur].stars]");f.evaluate("__start(__s.at)");g.wait_for_timeout(300);
        if l=='de':g.screenshot(path='ra_pz.png')
        f.evaluate("__g().solve()");g.wait_for_timeout(1500);r+=[c0,g.evaluate("[players[cur].coins,players[cur].stars,players[cur].rd.at]")]
        g.evaluate("goBack()");g.wait_for_timeout(500);g.evaluate("goBack()");g.wait_for_timeout(500);r.append(g.evaluate("curScr"));print(l,port,r,E,B);c.close()
