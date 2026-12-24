import lt
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    for port,l in((8107,'ar'),(8102,'ar'),(8107,'de')):
        c,g,E=lt.page(b,l,port);g.wait_for_timeout(3500);print(port,l,'بانر',g.evaluate("!!document.getElementById('bxBan')"))
        if l=='de':print(E);continue
        if port==8107:g.evaluate("bxBan.scrollIntoView({block:'center'})");g.screenshot(path='bl1.png')
        g.evaluate("soonTap('box')");g.wait_for_timeout(3000);f=g.frames[-1]
        if port==8107:g.screenshot(path='bl2.png')
        bad=f.evaluate("performance.getEntriesByType('resource').filter(r=>r.responseStatus>=400).map(r=>r.name)");c0=g.evaluate("players[cur].coins")
        f.click('#go');f.wait_for_timeout(7000)
        if port==8107:g.screenshot(path='bl3.png')
        print(bad,g.evaluate("[BXhost.prog(),BXhost.win(1,1),BXhost.win(1,1),BXhost.win(0,2),BXhost.prog(),players[cur].coins]"),c0);f.evaluate("setTimeout(()=>document.querySelector('#hud .ex').click(),50),0");g.wait_for_timeout(500);print(g.evaluate("[curScr,!!document.getElementById('bxWrap'),String(musicStart).length>40]"),E);c.close()
from PIL import Image
W=Image.new('RGB',(1170,800))
for i in range(3):W.paste(Image.open(f'bl{i+1}.png').convert('RGB'),(390*i,0))
W.save('bl.png')
