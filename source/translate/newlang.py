import json,os
from playwright.sync_api import sync_playwright
import t
R='/home/claude/tops-levels/';cfg=json.load(open(R+'config.json'))
cfg['langs']={"tr":{"n":"Türkçe","p":"lang/tr.json","v":1},"fa":{"n":"فارسی","p":"lang/fa.json","v":1}}
packs={'tr':dict(t={"ابدأ اللعب ◀":"Oyna ▶"},data=dict(Q2=[["geo",1,"Soru %d?"%i,"Evet%d"%i,["a","b","c"]] for i in range(20)])),'fa':dict(dir='rtl',t={"ابدأ اللعب ◀":"شروع بازی"})}
def f(r):
    u=r.request.url
    if '127.0.0.1' in u:return r.continue_()
    k='tops-levels/main/'
    if k in u:
        n=u.split(k)[1].split('?')[0];H={'Access-Control-Allow-Origin':'*'}
        if n=='config.json':return r.fulfill(json=cfg,headers=H)
        if n.startswith('lang/'):return r.fulfill(json=packs[n[5:7]],headers=H)
        if os.path.exists(R+n):return r.fulfill(path=R+n,headers=H)
    r.abort()
with sync_playwright() as p:
    b=p.chromium.launch()
    for loc in('tr-TR','fa-IR','de-DE','ar-SY'):
        c=b.new_context(viewport={'width':390,'height':800},locale=loc);c.route('**/*',f);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)[:150]))
        g.goto('http://127.0.0.1:8101/index.html');g.wait_for_timeout(5000)
        print(loc,g.evaluate("[LANG,document.documentElement.dir,spgo.innerText,Q2.length,tL('الإعدادات'),Object.values(LANGN).join()]"),E);c.close()
