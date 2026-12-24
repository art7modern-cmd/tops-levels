# فحص بطاقاتي واللغز ice: python3 lc.py de en ar
import lt,sys,base64
from playwright.sync_api import sync_playwright
from PIL import Image
import io
with sync_playwright() as p:
    b=p.chromium.launch()
    for l in sys.argv[1:]:
        c,g,E=lt.page(b,l);g.screenshot(path=f'p_{l}_home.png');g.evaluate("soonTap('cards')");g.wait_for_timeout(3000);f=[x for x in g.frames if x!=g.main_frame and x.query_selector('#tiles')][-1];g.screenshot(path=f'p_{l}_cards.png')
        if l!='ar':print(l,f.evaluate(lt.AR+"([document.body.innerText,...[...document.querySelectorAll('[aria-label],[alt]')].map(e=>(e.ariaLabel||'')+e.alt)].join('\\n'))"))
        W=Image.new('RGB',(270*8,338*2+338))
        i=0
        for gr in('fun','isl'):
            f.evaluate(f"__cards.setGroup('{gr}')");T=f.evaluate("[...document.querySelectorAll('#chips button')].map(b=>b.dataset.p)");S=f.evaluate("[...document.querySelectorAll('#tiles button')].map(b=>b.dataset.k)")
            for j,s in enumerate(S):
                f.evaluate("([t,s])=>{__cards.setText(t);return __cards.setStyle(s)}",[T[(j*3+(0 if gr=='fun' else 1))%len(T)],s]);g.wait_for_timeout(250)
                d=f.evaluate("__card.toDataURL('image/jpeg',.8)");im=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1])));W.paste(im.resize((270,338)),(270*(i%8),338*(i//8)));i+=1
                if l!='ar':import os;o=lt.R+'modules/cards/thumbs/'+l;os.makedirs(o,exist_ok=True);im.resize((192,240),Image.LANCZOS).save(o+'/'+s+'.webp',quality=82)
        W.save(f'cards_{l}.png')
        if l!='ar':g.wait_for_timeout(100);f.evaluate("__cards.setText('fuck you')");f.evaluate("__cards.draw()");print(f.evaluate("warn.innerText"))
        g.evaluate("go('g4')");g.wait_for_timeout(500);g.screenshot(path=f'p_{l}_g4.png')
        i=g.evaluate("CASES.findIndex(c=>c.id==='ice')");print('ice',i,g.evaluate("CASES.map(c=>c.t+'|'+c.lv)"))
        if i>=0:
            g.evaluate(f"closeM();startCase({i})");g.wait_for_timeout(1200);g.screenshot(path=f'p_{l}_ice.png');t=g.evaluate("document.querySelector('.screen.on').innerText+' '+[...document.querySelectorAll('.say,.bub')].map(e=>e.innerText)");print(t[:200].replace('\n','|'),g.evaluate("HINT.ice()"))
        print(E);c.close()
