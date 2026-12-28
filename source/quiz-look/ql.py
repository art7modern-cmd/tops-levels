import lt,sys
from lt import *
R2='/home/claude/tops-levels/';h0=lt.h
def h2(r):
    if 'main/patch.js' in r.request.url:return r.fulfill(body=open(R2+'patch.js').read()+open(R2+'source/questions/patch16.js').read()+open(R2+'source/quiz-look/look.js').read(),content_type='text/javascript',headers={'Access-Control-Allow-Origin':'*'})
    return h0(r)
lt.h=h2
from PIL import Image
with sync_playwright() as p:
    b=p.chromium.launch();c,g,E=lt.page(b,'ar',8107);g.wait_for_timeout(1200);F=[]
    def S(n):g.wait_for_timeout(700);g.screenshot(path=f'ql_{n}.png');F.append(f'ql_{n}.png')
    g.evaluate("()=>{const p=players[cur];ST();[3,2,2,1].forEach((v,i)=>p.st['g1:'+i]=v);[3,3,2,1].forEach((v,i)=>p.st['g2:'+i]=v);Object.assign(p.st,{'g3:mix':3,'g3:food':2,'g3:job':1,'g2:din':3,'g2:sci':2});persist()}")
    g.evaluate("go('g1')");S('g1')
    g.evaluate("go('g2')");g.evaluate("g2cats.scrollIntoView({block:'center'})");S('g2')
    g.evaluate("go('g3')");S('g3')
    def ask(ty,n):
        g.evaluate("""ty=>{let q;for(let i=0;i<80;i++){startStage(ty==='f'?'g1':'g2',ty==='f'?4:'geo');const k=G.Q.findIndex(x=>x.ty===ty&&(ty!=='c'||x.o.every(o=>o.length<11)));if(k>=0){G.Q[0]=G.Q[k];g1Q();return}}}""",ty);S(n)
    ask('c','c');g.evaluate("g1Ans([...document.querySelectorAll('#g1o .opt')].find(x=>x.dataset.v!==G.Q[0].a))");S('no')
    ask('f','f');ask('t','t');ask('w','w');print(E)
    I=[Image.open(f).convert('RGB') for f in F];w,h=I[0].size;s=560/w;W,H=560,int(h*s)
    for nm,L in(('a',I[:3]),('b',I[3:])):
        o=Image.new('RGB',((W+16)*len(L)-16,H),'#fff')
        for i,x in enumerate(L):o.paste(x.resize((W,H)),(i*(W+16),0))
        o.save(f'ql_{nm}.png')
