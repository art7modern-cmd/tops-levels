import t,os
from playwright.sync_api import sync_playwright
R='/home/claude/tops-levels/'
def h(r):
    u=r.request.url
    if '127.0.0.1' in u: return r.continue_()
    k='tops-levels/main/'
    if k in u:
        f=R+u.split(k)[1].split('?')[0]
        if os.path.exists(f): return r.fulfill(path=f,headers={'Access-Control-Allow-Origin':'*'})
    r.abort()
with sync_playwright() as p:
    b=p.chromium.launch()
    for l in('ar',):
        c=t.ctx(b,l);c.unroute('**/*');c.route('**/*',h);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)[:150]))
        g.goto('http://127.0.0.1:PORT/index.html');g.wait_for_timeout(2500);g.evaluate("closeM();go('home')");g.wait_for_timeout(800)
        print(l,g.evaluate("[!!document.querySelector('#jzBan')&&getComputedStyle(jzBan).display,[...document.querySelectorAll('#soonBox .sc')].map(e=>e.innerText.replace(/\\n/g,' | '))]"))
        if l=='ar':
            for m in('juice','cases','cards','kids'):
                g.evaluate(f"soonTap('{m}')");g.wait_for_timeout(2500);print(m,g.evaluate("[curScr,xmodT.textContent,[...document.querySelectorAll('iframe')].filter(f=>f.offsetWidth>50).map(f=>[f.id,f.offsetWidth,f.offsetHeight,(f.contentDocument.body.innerText||'').slice(0,60)])]"))
                g.evaluate("go('home')");g.wait_for_timeout(300)
        print(E);c.close()
