# فحص الغرفة: python3 lm.py de en
import lt,sys
from playwright.sync_api import sync_playwright
V="[...document.querySelectorAll('#top,#nav,#hint,.sheet.on,#toast')].map(e=>e.innerText+' '+[...e.querySelectorAll('[placeholder]')].map(x=>x.placeholder).join(' ')).join('\\n')"
with sync_playwright() as p:
    b=p.chromium.launch()
    for l in sys.argv[1:]:
        c,g,E=lt.page(b,l);print(l,g.evaluate("hasSec('mak')"));g.evaluate("openMak()");g.wait_for_timeout(2500);f=g.frames[-1]
        def chk(n,js='0',shot=1,w=450):
            try:f.evaluate(js)
            except Exception as e:print('ERR',n,str(e)[:200])
            g.wait_for_timeout(w);a=f.evaluate(lt.AR+"("+V+")");print(n,a) if a else None
            if shot:g.screenshot(path=f'p_{l}_{n}.png')
        chk('room');chk('lib',"openLib('read')",1,1500);N="document.querySelectorAll('#libB .ent').length";print(f.evaluate(N))
        for i in range(5):f.evaluate("[...document.querySelectorAll('#libB .chips button')][%d].click()"%i);print(i,f.evaluate(N),end=' ')
        f.evaluate("[...document.querySelectorAll('#libB .chips button')][1].click()");f.evaluate("document.querySelectorAll('#libB .ent')[12].click()");chk('read');chk('st',"openSt()",0);chk('list',"openLib('list')");chk('book',"openBook()",0)
        chk('box',"openBox()");chk('mem',"editMem()",0);chk('set',"openSheet&&openSheet('setS')" if 0 else "0",0)
        f.evaluate("closeAll()");g.wait_for_timeout(300);f.evaluate("document.querySelector('#nav button:nth-child(4)').click()");g.wait_for_timeout(900)
        f.evaluate("(document.querySelector('#safe')||document.querySelector('#vault')||document.querySelector('[id*=safe]')).dispatchEvent(new MouseEvent('click',{bubbles:true}))");chk('pin')
        for t in range(2):
            for k in '1234':f.evaluate("[...document.querySelectorAll('#kp button')].find(b=>b.innerText.trim()=='%s').click()"%k)
            f.evaluate("(()=>{const b=[...document.querySelectorAll('#kp button')].find(b=>/✓|✔|OK|✅/.test(b.innerText));b&&b.click()})()");chk('pin%d'%t,'0',0,1800)
        chk('safe',"showSafe()");chk('it',"editIt()");chk('vault',"openSheet&&0;0" if 0 else "vTab('diary')",0);f.evaluate("document.querySelectorAll('.sheet').forEach(s=>s.classList.toggle('on',s.id==='vaultS'))");chk('vault');chk('notes',"vTab('notes')",0);chk('pics',"vTab('pics')",0);chk('ed',"newEd()",0)
        print(E);c.close()
