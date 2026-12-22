import sys,json,http.server,threading,functools,hashlib
from playwright.sync_api import sync_playwright
A='/home/claude/tops-levels/android/app/src/main/assets'
def serve(d,p):
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
    s=http.server.ThreadingHTTPServer(('127.0.0.1',p),functools.partial(H,directory=d));threading.Thread(target=s.serve_forever,daemon=True).start()
serve(A,8101);serve('/home/claude/w/old',8102)
INIT="""(()=>{let s=7;Math.random=()=>{s=(s*16807)%2147483647;return s/2147483647};const T0=new Date('2026-12-21T10:00:00').getTime();const b=performance.now();const D=Date;Date=class extends D{constructor(...a){a.length?super(...a):super(T0)}static now(){return T0}};})();"""
P=dict(name='Ahmad',av='cap',fr='blue',stars=20,coins=300,pts=250,tier=1,st={"g1:0":3,"g1:1":2,"g4:glasses":3,"g4:lift":2,"g4:cat":3,"g4:outage":3,"g4:cake":3},gDay=20808,msgSlot=(20808*24+10)//3)
def ctx(b,lang,noclock=False):
    c=b.new_context(viewport={'width':390,'height':800},locale={'ar':'ar','en':'en-US','de':'de-DE'}[lang]);c.add_init_script(INIT)
    st=dict(players=[P],cur=0,opts=dict(sound=False,music=False,lang=lang,notifAsked=1,rated=1))
    c.add_init_script("if(!localStorage.tops_players)localStorage.tops_players=%s"%json.dumps(json.dumps(st)))
    c.route('**/*',lambda r:r.continue_() if '127.0.0.1' in r.request.url else r.abort())
    return c
STEPS=[('home',"closeM();go('home')"),('settings',"settings()"),('league',"closeM();go('league')"),('g1',"go('g1')"),('q0',"startStage('g1',0)"),('q2',"startStage('g1',2)"),
('word',"(()=>{const q=[...G.Q,...G.X].find(x=>x.ty==='w');if(q){G.Q[0]=q;G.i=0;g1Q()}})()"),('fact',"g1Done(true,null)"),('res',"G.ok=9;G.sc=120;quizEnd()"),
('g2',"closeM();go('g2')"),('g2q',"startStage('g2','his')"),('g2i',"quitQuiz();startStage('g2','isl')"),('g3',"quitQuiz();go('g3')"),('g3q',"startStage('g3','prov')"),('g3w',"(()=>{for(let z=0;z<30;z++){startStage('g3','thing');const q=G.Q.find(x=>x.ty==='w');if(q){G.Q[0]=q;g1Q();break}}})()"),('g3d',"g1Done(true,null)"),('g4',"quitQuiz();go('g4')"),('case0',"startCase(0)"),('case1',"startCase(1)"),('case5',"startCase(5)"),('closet',"go('closet')"),('frames',"clTab(1)"),
('arcade',"go('arcade')"),('memory',"agStart('memory')"),('sticks',"agStart('sticks')"),('match',"agStart('match')"),('money',"localStorage.tops_money=JSON.stringify({cur:M?M.cur:'€',budget:900,asked:1,dig:'en',items:[{a:120,c:'food',n:'',t:Date.now()},{a:45,c:'fun',n:'',t:Date.now()-1}]});moneyOpen()"),('madd',"mAdd()"),
('gift',"closeM();go('home');players[0].gDay=1;showGift()"),('share',"shareApp()"),('privacy',"privacy()"),('brain',"brainStart()"),('who',"closeM();go('who')"),('new',"go('new')")]
def run(b,port,lang,shots=None,errs=None):
    c=ctx(b,lang);pg=c.new_page();pg.on('pageerror',lambda e:errs.append(f'{lang}: {e}'))
    pg.goto(f'http://127.0.0.1:{port}/index.html');pg.wait_for_timeout(900);out={}
    for n,js in STEPS:
        try:pg.evaluate(js)
        except Exception as e:errs.append(f'{lang} {n}: {str(e)[:150]}')
        pg.wait_for_timeout(3600 if n in('memory','sticks','match') else 500)
        out[n]=pg.evaluate("[...document.querySelectorAll('.screen.on,#modal.on')].map(e=>e.innerText).join('\\n')")
        if shots is not None and (not shots or n in shots):pg.screenshot(path=f'/home/claude/w/s_{lang}_{n}.png')
    c.close();return out
if __name__=='__main__':
    import re
    with sync_playwright() as p:
        b=p.chromium.launch();E=[]
        if 'ar' in sys.argv:
            import copy;S0=STEPS[:];STEPS[:]=[x for x in STEPS if x[0]!='g2i'];o=run(b,8102,'ar',None,E);n=run(b,8101,'ar',None,E);STEPS[:]=S0
            for k in o:
                if o[k]!=n[k]:
                    a,c=o[k].split('\n'),n[k].split('\n');print('DIFF',k,[x for x in c if x not in a][:6],[x for x in a if x not in c][:6])
        for l in ('de','en'):
            if l in sys.argv:
                r=run(b,8101,l,[],E)
                for k,v in r.items():
                    x=[z for z in v.split('\n') if re.search('[\u0621-\u064a]',z)]
                    if x:print('ARABIC in',l,k,x[:5])
        print('ERR',E)
