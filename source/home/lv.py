from lt import *
with sync_playwright() as p:
    b=p.chromium.launch()
    for l,port in(('ar',8107),('en',8107),('ar',8102)):
        c,g,E=page(b,l,port);g.wait_for_timeout(1500)
        r=[g.evaluate("[!!document.getElementById('hGo'),hGrid.children.length,hTools.children.length,[...document.querySelectorAll('#home img')].filter(i=>i.src.includes('modules/home')&&!i.naturalWidth).length,document.querySelectorAll('#hGo').length]")]
        for q in("#jzBan","#csBan","#hTools button:nth-child(1)","#hTools button:nth-child(2)","#hTools button:nth-child(3)","#hTools button:nth-child(4)",".g4.hero","#hGo"):
            if not g.evaluate("q=>!!document.querySelector(q)",q):r.append(q+' -');continue
            g.evaluate("q=>document.querySelector(q).click()",q);g.wait_for_timeout(1300);r.append(g.evaluate("curScr+(document.querySelector('#modal.on')?'+m':'')"));g.evaluate("closeM();go('home')");g.wait_for_timeout(200)
        print(l,port,r,E)
        if port==8107 and l=='ar':g.screenshot(path='live.png')
        c.close()
