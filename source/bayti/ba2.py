import sys
import lt
from lt import *
CF=open(R+'config.json',encoding='utf8').read();i=CF.index('"id": "bayti"');j=CF.index('"hide"',i);CF=CF[:j]+'"open"'+CF[j+6:]
h0=lt.h
def h(r):
    if 'main/config.json' in r.request.url:return r.fulfill(body=CF,headers={'Access-Control-Allow-Origin':'*'})
    return h0(r)
lt.h=h
with sync_playwright() as p:
    b=p.chromium.launch()
    for l,port in(('ar',8107),('de',8107),('en',8102)) if 0 else (('ar',8107),('de',8107),('ar',8102)):
        c,g,E=page(b,l,port);g.wait_for_timeout(1200);g.evaluate("window.openUrl=u=>window.__u=u");B=[];g.on('response',lambda r:B.append(r.url[-50:]) if r.status>=400 else None)
        g.evaluate("hBy.click()");g.wait_for_timeout(1500);f=[x for x in g.frames if x!=g.main_frame and x.evaluate("!!window.__act")][0];r=[]
        bad="[...document.images].filter(i=>i.complete&&!i.naturalWidth).map(i=>i.src.slice(-30))"
        for k in('bed','liv','bat','fld'):
            f.evaluate("k=>__act(k)",k);g.wait_for_timeout(1200);r.append(f.evaluate("document.querySelector('#rmv.on .ttl').textContent"));r+=f.evaluate(bad)
            if k=='liv':
                g.screenshot(path=f'l_{l}{port}.png');f.evaluate("[...document.querySelectorAll('#stg>div')].find(e=>e.innerHTML.includes('msg')).click()");g.wait_for_timeout(500);r.append(g.evaluate("$('modal').classList.contains('on')"));g.evaluate("goBack()");f.evaluate("[...document.querySelectorAll('#stg>div')].find(e=>e.innerHTML.includes('▶')).click()");g.wait_for_timeout(600);r.append(g.evaluate("window.__u"))
            if k=='bat':g.screenshot(path=f'b_{l}{port}.png')
            g.evaluate("goBack()");g.wait_for_timeout(900);r.append(f.evaluate("document.querySelector('#hm').classList.contains('on')"))
        g.evaluate("goBack()");g.wait_for_timeout(400);print(l,port,r,g.evaluate("curScr+!!document.getElementById('byWrap')"),E,B);c.close()
