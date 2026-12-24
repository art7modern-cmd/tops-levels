from lt import *
from PIL import Image
t.serve('/home/claude/w/road/try',8131)
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':800},device_scale_factor=2);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)[:300]));g.on('response',lambda r:E.append(r.url) if r.status>399 and 'favicon' not in r.url else None)
    g.goto('http://127.0.0.1:8131/index.html');g.wait_for_timeout(1200);N=[];sh=lambda:(N.append(1),g.screenshot(path=f'z{len(N)}.png'))
    sh();g.evaluate("__s.at=26;__s.mp=3;for(let i=1;i<26;i++)__s.st[i]=1+i%3;__map()");g.wait_for_timeout(900);sh()
    g.evaluate("mv.scrollTop-=650");g.wait_for_timeout(600);sh();g.evaluate("mv.scrollTop=0");g.wait_for_timeout(600);sh()
    # كل الأنواع: صورة وحل
    done=set();bad=[]
    for k in range(1,140):
        if k%10==0 or k in(1,3,5,7,9,12,15):continue
        g.evaluate("k=>{__s.at=k;__start(k)}",k);y,L=g.evaluate("[__g().y,__g().L]")
        if y not in done and k>40:done.add(y);g.wait_for_timeout(350);sh()
        if y=='lock':
            u=g.evaluate("__g().uni")
            if u!=1:bad.append((k,'lock',u))
        pre=g.evaluate("__g().over")
        if pre:bad.append((k,y,'محلول من الأول'))
        if y=='mat':
            for q in range(1):g.evaluate("__g().solve()")
        else:g.evaluate("__g().solve()")
        g.wait_for_timeout(260 if y=='rot' else 20)
        if not g.evaluate("__g().over"):bad.append((k,y,L,'ما انحل'))
        h=g.evaluate("(()=>{const r=document.querySelector('.bd').getBoundingClientRect(),q=(document.querySelector('.kp')||document.querySelector('.bd')).getBoundingClientRect(),h=document.querySelector('.how').getBoundingClientRect();return[r.left,r.right,h.top,q.bottom]})()")
        if h[0]<0 or h[1]>390 or h[2]<50 or h[3]>745:bad.append((k,y,L,[round(x) for x in h]))
        # تلميحات لحد الحل
        if k%9==1:
            g.evaluate("k=>{__s.at=k;__start(k);for(let i=0;i<40&&!__g().over;i++)__g().hint()}",k)
    print('أخطاء',bad,E);n=len(N);o=Image.new('RGB',(400*6,810*2))
    for i in range(n):o.paste(Image.open(f'z{i+1}.png').convert('RGB').resize((390,800)),(i%6*400,i//6*810))
    o.save('z.png');print(n,done)
