import sys;RS=sys.argv[1];T=int(sys.argv[2])
import http.server,functools,threading,time
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',8140),functools.partial(H,directory='/home/claude/tops-levels/docs'));threading.Thread(target=s.serve_forever,daemon=True).start()
W='/home/claude/w/tvs5/';import os;os.makedirs(W,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-proxy-server']);E=[]
    def pg(w,h,tch=0):
        c=b.new_context(viewport={'width':w,'height':h},has_touch=bool(tch),device_scale_factor=1);c.add_init_script("if(!location.hash)window.TopsTV={toPhone(){},canSay(){return true},hush(){},say(t,l,n){(window.__say=window.__say||[]).push(t);setTimeout(()=>sayDone(n),900)}};window.TV_BK=['ws://127.0.0.1:8899']");g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)[:250]));return g
    av=['tops','teta','sami','lulu']
    if 'lan' in sys.argv:sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/lan');import phones;tv,ph=phones.join(b,E,W,av)
    else:
        tv=pg(1280,720);tv.goto('http://127.0.0.1:8140/tv/index.html');tv.wait_for_timeout(1500);code=tv.evaluate("TVT.code()");tv.screenshot(path=W+'1.png')
        ph=[pg(390,780,1) for _ in range(4)]
        for g,a in zip(ph,av):g.goto('http://127.0.0.1:8140/tv/index.html#'+code);g.wait_for_selector('[data-a]');g.click(f'[data-a={a}]')
    tv.wait_for_timeout(700);tv.screenshot(path=W+'2.png');ph[0].screenshot(path=W+'p1.png');ph[1].click('[data-r]');tv.wait_for_timeout(400);tv.screenshot(path=W+'2.png');ph[1].screenshot(path=W+'p_w.png');ph[0].screenshot(path=W+'p1.png');print('غير الأدمن عنده ابدأ؟',ph[1].locator('[data-g]').count());ph[0].click('[data-m]');ph[0].wait_for_timeout(200)
    for r in RS:
        ph[0].locator('[data-md=w]' if r=='w' else f'[data-r0={r}]').dispatch_event('click')
    ph[0].screenshot(path=W+'p_menu.png');ph[0].click('[data-ok]');ph[0].wait_for_timeout(200);ph[0].screenshot(path=W+'p_lob.png');ph[0].click('[data-g]');tv.wait_for_timeout(900);ph[0].click('[data-n]');tv.wait_for_timeout(700);ph[0].click('[data-n]');tv.wait_for_timeout(300);PLN=tv.evaluate('TVT.plan()');print('الخطة',PLN);sys.argv[1]=='w' and tv.evaluate('TVT.fast()')
    t=time.time();SH={};LOG=[];last=None
    def sh(n,g):
        if n not in SH:SH[n]=1;g.screenshot(path=W+n+'.png')
    while time.time()-t<T:
        st=tv.evaluate("TVT.st()");R=tv.evaluate("TVT.r()");tag=R+'_'+st
        if tag!=last:LOG.append(tag);last=tag;seenA=0
        if st=='i':
            tv.wait_for_timeout(500);sh('i_'+R,tv);
            if ph[0].locator('[data-g]').count():ph[0].click('[data-g]')
        elif st in('q','g'):
            tv.wait_for_timeout(1200);sh('T_'+tag,tv);a=tv.evaluate("TVT.q().a")
            for k,g in enumerate(ph):
                try:g.locator('.an button').nth(a if k<3 else (a+1)%4).click(timeout=800)
                except Exception as e:E.append(tag+' click')
            tv.wait_for_timeout(900)
        elif st=='qk':
            sh('T_qk',tv);sh('P_qk',ph[1]);tv.wait_for_timeout(500)
        elif st=='lt':
            tu=tv.evaluate("TVT.c().tu");li=tv.evaluate("TVT.c().li")
            if tu:
                tv.wait_for_timeout(500);sh('T_lt',tv)
                for g in ph:
                    if g.evaluate("sessionStorage.tv_id").replace('_','')==li:sh('P_liar',g)
                    else:sh('P_word',g)
                ph[0].click('[data-n]');tv.wait_for_timeout(250)
            else:tv.wait_for_timeout(300)
        elif st=='v':
            tv.wait_for_timeout(300);sh('P_v_'+R,ph[1])
            tg=tv.evaluate("TVT.c().li") if 0 else None
            for k,g in enumerate(ph):
                B=g.locator('.gr button:not([disabled])')
                try:B.nth(0 if k else 1).click(timeout=800)
                except Exception as e:E.append(tag+' vote')
            tv.wait_for_timeout(900)
        elif st=='lg':
            sh('T_lg',tv)
            for g in ph:
                if g.locator('.an button').count():sh('P_lg',g);g.locator('.an button').nth(0).click()
            tv.wait_for_timeout(400)
        elif st=='tug':
            if tv.evaluate("TVT.c().go"):
                for _ in range(4):
                    for k,g in enumerate(ph):
                        for _ in range(8 if k==1 else 0):g.dispatch_event('#tp','pointerdown') if tv.evaluate("TVT.st()")=='tug' and g.locator('#tp').count() else 0
                sh('T_tug',tv);sh('P_tug',ph[1])
            else:tv.wait_for_timeout(200)
        elif st=='ac':
            tv.wait_for_timeout(700);sh('T_ac',tv);by=tv.evaluate("TVT.c().by")
            for g in ph:
                if g.locator('[data-sw]').count():sh('P_ac',g);g.locator('[data-a]').nth(1).click()
                else:sh('P_ac2',g)
            tv.wait_for_timeout(400)
        elif st=='nu':
            tv.wait_for_timeout(400)
            for k,g in enumerate(ph):
                for d in str([180,365,20,2100][k]):g.click(f'[data-k="{d}"]')
                if k==1:sh('P_nu',g);sh('T_nu',tv)
                g.click('[data-k=ok]')
            tv.wait_for_timeout(600)
        elif st=='bm':
            for g in ph:
                if g.locator('[data-bp]').count():
                    sh('P_bm',g);tv.wait_for_timeout(1000);sh('T_bm',tv)
                    try:g.click('[data-bp]',timeout=300)
                    except Exception:pass
                    break
                else:sh('P_bm2',g)
        elif st=='r':
            tv.wait_for_timeout(500);sh('T_r_'+R,tv);sh('P_r_'+R,ph[0]);tv.wait_for_timeout(300)
            if ph[0].locator('[data-n]').count():ph[0].click('[data-n]')
        elif st=='b':
            tv.wait_for_timeout(500)
            if ph[0].locator('[data-n]').count():ph[0].click('[data-n]')
        elif st=='end':break
        tv.wait_for_timeout(80)
    print(LOG);print(tv.evaluate("TVT.pl.map(p=>p.av+p.sc)"),E)
from PIL import Image
def mont(L,w,h,c,o):
    L=[f for f in L if os.path.exists(W+f+'.png')];m=Image.new('RGB',(c*(w+6),((len(L)+c-1)//c)*(h+6)))
    for i,f in enumerate(L):m.paste(Image.open(W+f+'.png').convert('RGB').resize((w,h)),(i%c*(w+6),i//c*(h+6)))
    m.save(W+o)
mont(sorted(f[:-4] for f in os.listdir(W) if f[:2] in('T_','i_')),640,360,3,'TV2.png');mont(['p_menu','p_lob']+sorted(f[:-4] for f in os.listdir(W) if f[:2]=='P_'),280,560,7,'PH2.png')
