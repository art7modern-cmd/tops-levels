# فحص حزم اللغات على النسخة المنشورة ٧: python3 lt.py de en
import t,os,sys,json,base64
from playwright.sync_api import sync_playwright
R='/home/claude/tops-levels/';t.serve('/home/claude/w/v7/base/assets',8107)
def h(r):
    u=r.request.url
    if '127.0.0.1' in u:return r.continue_()
    k='tops-levels/main/'
    if k in u:
        f=R+u.split(k)[1].split('?')[0]
        if os.path.exists(f):return r.fulfill(path=f,headers={'Access-Control-Allow-Origin':'*'})
    r.abort()
AR="(s=>[...new Set((s.match(/[^\\n]*[\\u0621-\\u064a][^\\n]*/g)||[]))].slice(0,12))"
VIS="[...document.querySelectorAll('.screen.on,#modal.on')].map(e=>e.innerText).join('\\n')"
def page(b,l,port=8107):
    c=t.ctx(b,l);c.unroute('**/*');c.route('**/*',h);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)[:200]));g.on('console',lambda m:E.append(m.text[:200]) if 'pack' in m.text or 'lang js' in m.text else None)
    g.goto(f'http://127.0.0.1:{port}/index.html');g.wait_for_timeout(4500);g.reload();g.wait_for_timeout(3500);g.evaluate("closeM();go('home')");g.wait_for_timeout(500);return c,g,E
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch()
    for l in sys.argv[1:]:
        c,g,E=page(b,l);S=lambda n:g.screenshot(path=f'/home/claude/w/p_{l}_{n}.png')
        print(l,g.evaluate("[LANG,document.documentElement.className,MSGS.length,RECIPES.length,RECIPES.map(r=>r.n).filter(x=>/[ء-ي]/.test(x))]"));S('home')
        def chk(n,js,shot=1,w=600):
            try:g.evaluate(js)
            except Exception as e:print('ERR',n,str(e)[:200])
            g.wait_for_timeout(w);a=g.evaluate(AR+"("+VIS+")");print(n,a) if a else None
            if shot:S(n)
        for i in range(72):chk('msg%d'%i,"(()=>{const o=todayMsg;todayMsg=()=>MSGS[%d];showMsg();todayMsg=o})()"%i,i==23,30)
        chk('ans',"document.querySelector('#modal .btn.blue[onclick*=outerHTML]')&&0;(()=>{const o=todayMsg;todayMsg=()=>MSGS[23];showMsg();todayMsg=o;document.querySelector('#modal [onclick*=outerHTML]').click()})()",0)
        chk('kitchen',"closeM();go('kitchen')");chk('search',"kq.value='maqluba';kDraw()",0);print('بحث',g.evaluate("kgrid.children.length"))
        chk('rec',"kOpen('maqluba')");chk('rec2',"kServ(1);kServ(1);recipe.scrollTop=520")
        for i in g.evaluate("RECIPES.map(r=>r.id)"):chk('r_'+i,f"kOpen('{i}')",0,40)
        chk('shop',"['maqluba','koshari','w_burger','ful','yalanji'].forEach(i=>{kOpen(i);kShopAdd()});kShopOpen()")
        print(g.evaluate("RECIPES.flatMap(r=>shItems(r,1)).map(x=>x.name).filter(x=>/[ء-ي]/.test(x))"),g.evaluate("(()=>{let r;const o=shareText;shareText=x=>r=x;kShopShare();shareText=o;return r})()")[:900])
        for n,js in [('pick1','kPick()'),('pick2',"kStep2('any')"),('pick3',"kStep3(999)"),('pick4','kRes(4)'),('empty',"closeM();kShopClearYes();kShopOpen()"),('fav',"closeM();go('kitchen');kCat('fav')"),('timer',"kCat('all');kOpen('maqluba');kTimer(0)")]:chk(n,js,n in('pick2','pick4','timer'))
        chk('timerend',"kT.end=0;kTick()",0)
        g.evaluate("closeM();kOpen('maqluba')");d=g.evaluate("kCardMake()");open(f'p_{l}_card.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        chk('card',"kShareCard()",1,2500);print(g.evaluate("(()=>{let r;const o=shareText;shareText=x=>r=x;kShare();shareText=o;return r})()")[:500])
        print('E',E);c.close()
