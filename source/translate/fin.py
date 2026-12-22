import t,os
exec(open('on.py').read().split('with sync')[0])
from PIL import Image
S=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for loc in('de-DE','ar'):
        c=b.new_context(viewport={'width':390,'height':800},locale=loc);c.route('**/*',h);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)[:150]))
        def sh(n):
            g.screenshot(path=f'f_{loc}_{n}.png');S.append(f'f_{loc}_{n}.png')
        g.goto('http://127.0.0.1:8101/index.html');g.wait_for_timeout(5200);sh('lang')
        g.click('#mc button:has-text("%s")'%('العربية' if loc=='ar' else 'English'));g.wait_for_timeout(3500);sh('splash');print(loc,g.evaluate("[LANG,opts.langPick,document.querySelector('#modal').classList.contains('on')]"))
        g.evaluate("go('new')");g.fill('#nm','Ali');g.evaluate("step2();savePlayer()");g.wait_for_timeout(2500);g.evaluate("closeM()");g.wait_for_timeout(1500);g.evaluate("closeM();home.scrollBy(0,330)");g.wait_for_timeout(4000);sh('home')
        g.evaluate("home.scrollBy(0,2000)");g.wait_for_timeout(400);sh('end');g.evaluate("go('g2');document.querySelector('#g2').scrollBy(0,2000)");g.wait_for_timeout(400);sh('cats')
        print(g.evaluate("Q2.map((q,i)=>({q,i})).filter(x=>x.q[0]==='isl').length"),E)
        g.reload();g.wait_for_timeout(5000);print('بعد إعادة الفتح قائمة اللغة:',g.evaluate("document.querySelector('#modal').classList.contains('on')"));c.close()
W=Image.new('RGB',(5*264,2*537),'white')
for i,s in enumerate(S):W.paste(Image.open(s).convert('RGB').resize((260,533)),((i%5)*264,(i//5)*537))
W.save('sheet.png')
