# العصاير جوّا توبس: python3 ljz.py
import lt
from playwright.sync_api import sync_playwright
from PIL import Image
S=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for port,l in((8107,'ar'),(8102,'ar'),(8107,'de')):
        c,g,E=lt.page(b,l,port);B=[];g.on('response',lambda r:B.append(r.url) if r.status>=400 else None);g.on('requestfailed',lambda r:B.append('X'+r.url[-60:]))
        g.evaluate("players[cur].juiceLvl=6;players[cur].coins=300;soonTap('juice')");g.wait_for_timeout(2600);f=[x for x in g.frames if x!=g.main_frame][-1]
        def shot(n):
            q=f'jz_{port}{l}_{n}.png';g.screenshot(path=q);S.append(q)
        if port==8107:shot('0')
        g.wait_for_timeout(4500);print(E,B[:3]);f.wait_for_function("!document.querySelector('#intro')",timeout=9000)
        if l!='ar':print('عربي',f.evaluate(lt.AR+"(document.body.innerText)"))
        if port==8107:shot('1')
        f.evaluate("document.querySelector('#giftBtn').click()");g.wait_for_timeout(400);f.evaluate("document.querySelector('#msg [data-close]').click()");f.evaluate("document.querySelector('#wheelBtn').click()");g.wait_for_timeout(600)
        if port==8107:shot('2')
        f.evaluate("document.querySelector('#spinBtn').click()");g.wait_for_timeout(6500);f.evaluate("document.querySelectorAll('.ov:not(.hide) [data-close]').forEach(b=>b.click())");g.wait_for_timeout(300)
        f.evaluate("document.querySelector('#playBtn').click()");g.wait_for_timeout(2200)
        if port==8107:shot('3')
        n=0
        while n<60:
            sol=f.evaluate("(()=>{const j=__juice,G=j.G,s=j.solve(G.st.map(b=>b.slice()),300000,G.ice&&G.ice.n>0?G.ice.i:-1,G.ice&&G.ice.n>0?G.ice.n:0);return Array.isArray(s)&&s.length?s[0]:null})()")
            if not sol:break
            f.evaluate("([i,j])=>{__juice.tap(i);__juice.tap(j)}",sol);n+=1
            for _ in range(40):
                g.wait_for_timeout(100)
                if not f.evaluate("__juice.busy"):break
        g.wait_for_timeout(3300)
        if port==8107:shot('4')
        g.wait_for_timeout(6500)
        if port==8107:shot('5')
        print(port,l,'حركات',n,g.evaluate("[players[cur].juiceLvl,players[cur].coins,JSON.stringify(players[cur].jz)]"),B[:4],E)
        f.evaluate("setTimeout(()=>{document.querySelector('#winHome').click();document.querySelector('#closeBtn').click()},50),0");g.wait_for_timeout(500);print(g.evaluate("[curScr,!!document.getElementById('jzWrap')]"));c.close()
W=Image.new('RGB',(293*6,600*2))
for i,q in enumerate(S):W.paste(Image.open(q).convert('RGB').resize((293,600)),(293*(i%6),600*(i//6)))
W.save('jz.png')
