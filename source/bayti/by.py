import sys
from lt import *
from PIL import Image
L=sys.argv[1:] or ['ar']
with sync_playwright() as p:
    b=p.chromium.launch()
    for l in L:
        port=8107
        if l=='old':port,l=8102,'ar'
        c,g,E=page(b,l,port);g.wait_for_timeout(1200);B=[];g.on('response',lambda r:B.append(r.url[-60:]) if r.status>=400 else None);g.on('requestfailed',lambda r:B.append('X'+r.url[-60:]))
        n=[0];sh=lambda:(n.__setitem__(0,n[0]+1),g.screenshot(path=f'byy_{n[0]}.png'))
        g.evaluate("hBy.scrollIntoView({block:'center'})");g.wait_for_timeout(500);sh()
        g.evaluate("hBy.click()");g.wait_for_timeout(1800);f=[x for x in g.frames if x!=g.main_frame and x.evaluate("!!window.__act")][0];sh()
        f.evaluate("__act('gar')");g.wait_for_timeout(1300);f.evaluate("document.querySelectorAll('.pt')[0].click()");g.wait_for_timeout(500);sh()
        f.evaluate("document.querySelector('.fc').click()");g.wait_for_timeout(400);f.evaluate("document.querySelectorAll('.pt')[0].click()");g.wait_for_timeout(800);sh();g.wait_for_timeout(1200)
        C0=g.evaluate("players[cur].coins")
        f.evaluate("(()=>{const n=Date.now(),z=__S;z.o=5;z.p=[{f:'dai',s:3,t:n-9e9,d:1e5},{f:'tul',s:2,t:n-5e4,d:1e5},{f:'rose',s:3,t:n-9e9,d:1e5},{f:'sun',s:3,t:n-5e4,d:1e5},{f:'jas',s:1,t:n-9e9,d:1e5},null];BYhostSave=0;__draw()})()");g.wait_for_timeout(600);sh()
        f.evaluate("document.querySelectorAll('.pt')[2].click()");g.wait_for_timeout(1800);print(C0,g.evaluate("[players[cur].coins,JSON.stringify(players[cur].by)]"))
        g.evaluate("goBack()");g.wait_for_timeout(700);sh();r=[g.evaluate("curScr")]
        g.evaluate("players[cur].coins=9000");f.evaluate("__shop()");g.wait_for_timeout(500);sh()
        for q in('bush','path','jars','lantern','lemontree','olive','well','hive','pond','swing','fountain','mill','stall','scare','pergola'):
            f.evaluate("q=>{__shop();document.querySelector('.fc[data-i='+q+']').click()}",q);g.wait_for_timeout(480)
        g.wait_for_timeout(700);r.append(g.evaluate("players[cur].coins"));sh();f.evaluate("hv.scrollLeft=9999");g.wait_for_timeout(200);sh()
        f.evaluate("__arr(1)");g.wait_for_timeout(500);e=f.query_selector('.it[data-id=fountain]').evaluate("e=>{e.scrollIntoView({block:'center',inline:'center'});const r=e.getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]}")
        a=f.evaluate("''+__S.w.fountain");g.mouse.move(*e);g.mouse.down();g.mouse.move(e[0]-60,e[1]+30,steps=5);sh();g.mouse.up();r+=[a,f.evaluate("''+__S.w.fountain")];g.evaluate("goBack()")
        f.evaluate("__act('bed')");g.wait_for_timeout(1300);sh();f.evaluate("__act('fld');__act('bat')");g.wait_for_timeout(300)
        g.wait_for_timeout(2000);f.evaluate("__act('liv')");g.wait_for_timeout(900);r.append(g.evaluate("[$('modal').classList.contains('on'),$('modal').contains(document.elementFromPoint(195,400))]"));g.evaluate("goBack()")
        for k in('lib','kit'):
            f.evaluate("k=>__act(k)",k);g.wait_for_timeout(1200);r.append(g.evaluate("curScr+' '+!!document.getElementById('byWrap')"));g.evaluate("go('home')");g.wait_for_timeout(1500);r.append(g.evaluate("curScr+' '+!!document.getElementById('byWrap')"));f=[x for x in g.frames if x!=g.main_frame and x.evaluate("!!window.__act")][0]
        g.evaluate("goBack()");g.wait_for_timeout(500);r.append(g.evaluate("curScr+' '+!!document.getElementById('byWrap')+hBy.innerText"));print(l,port,r,E,B)
        c.close()
    im=[Image.open(f'byy_{i}.png').convert('RGB').resize((390,800)) for i in range(1,n[0]+1)];o=Image.new('RGB',(390*6+50,800*2+10))
    for i,x in enumerate(im):o.paste(x,(i%6*400,i//6*810))
    o.save('byy.png')
