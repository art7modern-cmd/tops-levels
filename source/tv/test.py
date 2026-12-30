import sys,os,http.server,functools,threading,time
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',8140),functools.partial(H,directory='/home/claude/tops-levels/docs'));threading.Thread(target=s.serve_forever,daemon=True).start()
W='/home/claude/w/tvs/';import os;os.makedirs(W,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-proxy-server']);E=[]
    def pg(w,h,tch=0):
        c=b.new_context(viewport={'width':w,'height':h},has_touch=bool(tch),device_scale_factor=1);c.add_init_script("if(!location.hash)window.TopsTV={toPhone(){},canSay(){return true},hush(){},say(t,l,n){(window.__say=window.__say||[]).push(t);setTimeout(()=>sayDone(n),900)}};window.TV_BK=['ws://127.0.0.1:8899']");g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)[:250]));return g
    av=['tops','teta','sami','lulu']
    if 'lan' in sys.argv: # السيرفر الحقيقي (lan/run.sh): المضيف بإطار التطبيق، اتنين من شبكة البيت، والرابع بالطريقة القديمة
        sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/lan');import phones;tv,ph=phones.join(b,E,W,av)
    else:
        tv=pg(1280,720);tv.goto('http://127.0.0.1:8140/tv/index.html');tv.wait_for_timeout(1500);code=tv.evaluate("TVT.code()");tv.screenshot(path=W+'1.png')
        ph=[pg(390,780,1) for _ in range(4)]
        for g,a in zip(ph,av):g.goto('http://127.0.0.1:8140/tv/index.html#'+code);g.wait_for_selector('[data-a]');g.click(f'[data-a={a}]')
    tv.wait_for_timeout(700);tv.screenshot(path=W+'2.png');ph[0].screenshot(path=W+'p1.png');ph[1].click('[data-r]');tv.wait_for_timeout(400);tv.screenshot(path=W+'2.png');ph[1].screenshot(path=W+'p_w.png');ph[0].screenshot(path=W+'p1.png');print('غير الأدمن عنده ابدأ؟',ph[1].locator('[data-g]').count());ph[0].click('[data-g]');tv.wait_for_timeout(2500);ph[0].click('[data-n]');n=3;seen=set();t=time.time();last=0
    while time.time()-t<(170 if "lan" in sys.argv else 100):
        st=tv.evaluate("TVT.st()");sq=tv.evaluate("TVT.pl.map(p=>p.sc).join()+TVT.st()")
        if st=='i':
            tv.wait_for_timeout(300)
            if 'i' not in seen:pass  # أول جولة بتبلّش لحالها بعد الافتتاح
            else:
                for g in ph[1:]:g.click('[data-r]')
                tv.wait_for_timeout(200);ph[0].screenshot(path=W+'p_i.png');tv.screenshot(path=W+'i.png');ph[0].click('[data-g]')
            seen.add('i');tv.wait_for_timeout(700)
        if st in('q','g') and sq!=last:
            last=sq;tv.wait_for_timeout(700)
            if st not in seen:tv.wait_for_timeout(2500 if st=='g' else 0);tv.screenshot(path=W+st+'.png');ph[1].screenshot(path=W+'p_'+st+'.png')
            a=tv.evaluate("TVT.q().a")
            for i,g in enumerate(ph):
                try:g.locator('.an button').nth(a if i<3 else (a+1)%4).click(timeout=1500)
                except Exception as e:E.append('click '+str(e)[:80])
            tv.wait_for_timeout(1000);f='r_'+st
            if f not in seen:
                tv.screenshot(path=W+f+'.png');ph[0].screenshot(path=W+'p_r.png');seen.add(f)
                if st=='q':
                    ph[0].click('[data-p]');tv.wait_for_timeout(3500);print('استراحة',tv.evaluate("[TVT.st(),!!document.getElementById('pz')]"));ph[0].click('[data-n]')
        if st=='d' and 'd' not in seen:
            tv.wait_for_timeout(600)
            for i,g in enumerate(ph):
                bx=g.locator('#cv').bounding_box();g.locator('[data-c]').nth(i+1).click()
                g.mouse.move(bx['x']+80,bx['y']+80);g.mouse.down()
                for k in range(26):import math;g.mouse.move(bx['x']+170+70*math.cos(k/4),bx['y']+120+60*math.sin(k/4))
                g.mouse.up()
            tv.wait_for_timeout(700);tv.screenshot(path=W+'d.png');ph[2].screenshot(path=W+'p_d.png');tv.evaluate("TVT.skip()");tv.wait_for_timeout(1800);ph[0].screenshot(path=W+'p_v.png')
            for g,v in zip(ph,(1,0,1,1)):
                g.locator('.gr button').nth(v).click()
            tv.wait_for_timeout(2200);tv.screenshot(path=W+'v.png')
        if st in('b','end') and st not in seen:tv.wait_for_timeout(1500 if st=='b' else 5200);tv.screenshot(path=W+st+'.png')
        seen.add(st)
        if st=='end':break
        tv.wait_for_timeout(150)
    ph[0].screenshot(path=W+'p_end.png');print(tv.evaluate('window.__say'));print(sorted(seen),tv.evaluate("TVT.pl.map(p=>p.av+p.sc)"),E)
from PIL import Image
def mont(L,w,h,c,o):
    m=Image.new('RGB',(c*(w+8),((len(L)+c-1)//c)*(h+8)))
    for i,f in enumerate(L):
        if os.path.exists(W+f+'.png'):m.paste(Image.open(W+f+'.png').convert('RGB').resize((w,h)),(i%c*(w+8),i//c*(h+8)))
    m.save(W+o)
mont(['2','i','r_q','end'],760,428,2,'TV.png');mont(['p1','p_w','p_i','p_r','p_end'],312,624,5,'PH.png')
