import json,t,os
from playwright.sync_api import sync_playwright
R='/home/claude/tops-levels/'
cfg=json.load(open(R+'config.json'));pack=dict(t={"ديني":"X-Kultur","🎲 خليط":"XMix"},data=dict(Q2=[["geo",1,"XFrage %d?"%i,"Ja%d"%i,["a","b","c"],"T"] for i in range(40)],MSGS=[["mom","joke","XNachricht",""]]),show=["g2","msgs"],js="window.__pj=1",css=".zz{color:red}")
cfg['langs']={"de":{"p":"lang/de.json","v":1},"tr":{"n":"Türkçe","p":"lang/tr.json","v":1}};cfg['notif']={"de":{"title":"T","msgs":["m"]}}
def h(on):
    def f(r):
        u=r.request.url
        if '127.0.0.1' in u:return r.continue_()
        if not on[0]:return r.abort()
        k='tops-levels/main/'
        if k in u:
            n=u.split(k)[1].split('?')[0];H={'Access-Control-Allow-Origin':'*'}
            if n=='config.json':return r.fulfill(json=cfg,headers=H)
            if n=='lang/de.json':return r.fulfill(json=pack,headers=H)
            if os.path.exists(R+n):return r.fulfill(path=R+n,headers=H)
        r.abort()
    return f
Q="[LANG,window.curScr||'',[...document.querySelectorAll('.game')].filter(e=>e.offsetHeight).map(e=>e.querySelector('h3').innerText),hasSec('g2'),!!window.__pj,Q2.length,Object.keys(LANGN)]"
with sync_playwright() as p:
    b=p.chromium.launch();on=[True];c=b.new_context(viewport={'width':390,'height':800},locale='de-DE');c.route('**/*',h(on));g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)[:200]))
    g.goto('http://127.0.0.1:8101/remote.js');g.evaluate("localStorage.tops_players=%s"%json.dumps(json.dumps(dict(players=[t.P],cur=0,opts=dict(lang='de',sound=False,music=False,notifAsked=1,rated=1)))))
    g.goto('http://127.0.0.1:8101/index.html');g.wait_for_timeout(4000);print('حزمة أول فتحة',g.evaluate(Q))
    on[0]=False;g.reload();g.wait_for_timeout(1500);g.evaluate("closeM();go('home')");g.wait_for_timeout(700);print('بلا نت',g.evaluate(Q))
    g.evaluate("closeM();startStage('g2',0)");g.wait_for_timeout(400);print(g.evaluate("g1q.innerText"));g.evaluate("quitQuiz();go('home');showMsg()");print(g.evaluate("mc.innerText")[:80],E)
