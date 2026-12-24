import t,os
exec(open('on.py').read().split('with sync')[0])
from PIL import Image
S=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for port,l in((8102,'ar'),(8101,'ar'),(8101,'de'),(8101,'en')):
        c=t.ctx(b,l);c.unroute('**/*');c.route('**/*',h);c.add_init_script("window.__m=[];window.AppInventor={setWebViewString:m=>__m.push(m),getWebViewString:()=>''}")
        g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)[:150]))
        def sh(n):
            f=f'k_{port}_{l}_{n}.png';g.screenshot(path=f);S.append(f)
        g.goto(f'http://127.0.0.1:{port}/index.html');g.wait_for_timeout(2500);g.evaluate("closeM();go('home')");g.wait_for_timeout(5500)
        print(port,l,'تنبيه:',g.evaluate("[!!document.getElementById('updB'),document.querySelector('#modal').classList.contains('on')]"))
        if port==8102:
            sh('upd');g.evaluate("closeM()");g.wait_for_timeout(300);sh('bar');g.click('#updB');print(g.evaluate("__m.filter(x=>x.startsWith('url'))"))
        g.evaluate("closeM();soonTap('kids')");g.wait_for_timeout(2000)
        T=[g.evaluate("xmodB.innerText")]
        if port==8101:sh('home')
        for js in("__kids.lesson('w')","__kids.go(1)","__kids.lesson('p');__kids.go(1);__kids.go(1);__kids.go(1)","__kids.lesson('j','dua')","__kids.lesson('j','ikh')","__kids.lesson('q')"):
            g.evaluate(js);g.wait_for_timeout(500);T.append(g.evaluate("xmodB.innerText"))
            if l=='de' or (l=='en' and 'lesson(\'p' in js):sh(str(len(T)))
        print(E,hash(tuple(T[:-1])));c.close()
W=Image.new('RGB',(7*264,2*537),'white')
for i,s in enumerate(S[:14]):W.paste(Image.open(s).convert('RGB').resize((260,533)),((i%7)*264,(i//7)*537))
W.save('sheet.png');print(S)
