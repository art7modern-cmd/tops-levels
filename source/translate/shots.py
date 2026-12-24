import t,os,sys
exec(open('on.py').read().split('with sync')[0])
os.makedirs('raw',exist_ok=True)
P=dict(t.P,name='Sami',av='sami') if 0 else t.P
def shoot(b,l):
    c=b.new_context(viewport={'width':390,'height':728},device_scale_factor=2.2,locale='de-DE' if l=='de' else 'en-US');c.add_init_script(t.INIT)
    import json
    st=dict(players=[dict(t.P,name='Sami',av='boy1' if 0 else t.P['av'])],cur=0,opts=dict(sound=False,music=False,lang=l,notifAsked=1,rated=1))
    c.add_init_script("if(!localStorage.tops_players)localStorage.tops_players=%s"%json.dumps(json.dumps(st)));c.route('**/*',h)
    g=c.new_page();g.goto('http://127.0.0.1:8101/index.html');g.wait_for_timeout(3000);g.evaluate("var z=document.getElementById('safeTopCss');z&&z.remove();closeM();go('home')");g.wait_for_timeout(1500)
    s=lambda n:g.screenshot(path=f'raw/{l}_{n}.png')
    s('home')
    g.evaluate("closeM();startCase(0)");g.wait_for_timeout(1500);g.evaluate("closeM()");g.wait_for_timeout(9000);s('case')
    g.evaluate("go('g1');startStage('g1',0)");g.wait_for_timeout(600)
    g.evaluate("(()=>{const q=[...G.Q,...G.X].find(x=>x.ty!=='tf'&&x.ty!=='w'&&x.o&&x.o.length===4)||G.Q[0];G.Q[0]=q;G.i=0;g1Q()})()");g.wait_for_timeout(500);s('flag')
    g.evaluate("quitQuiz();startStage('g2','sci')");g.wait_for_timeout(500)
    for z in range(25):
        if g.evaluate("G.Q[G.i].ty!=='w'&&!/richtig|True|Is the|Ist die/i.test(G.Q[G.i].q||'')&&document.querySelectorAll('#g1o .opt, .opt').length>=4"):break
        g.evaluate("quitQuiz();startStage('g2','sci')");g.wait_for_timeout(250)
    s('quiz')
    g.evaluate("(()=>{for(let z=0;z<80;z++){quitQuiz();startStage('g3','story');const i=G.Q.findIndex(x=>x.ty!=='tf'&&x.ty!=='t'&&x.ty!=='w'&&x.o&&x.o.length===4&&/Rapunzel|Schneewittchen|Snow White|Pinocchio/.test(x.a));if(i>=0){G.Q[0]=G.Q[i];G.i=0;g1Q();return}}})()");g.wait_for_timeout(500);s('emoji')
    g.evaluate("quitQuiz();go('arcade')");g.wait_for_timeout(600);s('arcade')
    g.evaluate("go('home');soonTap('kids')");g.wait_for_timeout(1500);g.evaluate("__kids.lesson('p');__kids.go(1);__kids.go(1)");g.wait_for_timeout(1500);s('kids')
    g.evaluate("window.__kidsOn=0;go('home');soonTap('juice')");g.wait_for_timeout(2000)
    f=[x for x in g.frames if x!=g.main_frame and x.evaluate("!!document.getElementById('playBtn')")][0];s('juice0');f.evaluate("playBtn.click()");g.wait_for_timeout(2500);s('juice');c.close()
if __name__=='__main__':
    with sync_playwright() as p:
        b=p.chromium.launch()
        for l in('de','en'):shoot(b,l)
    from PIL import Image
    n=['home','juice0','juice','case','flag','quiz','emoji','arcade','kids'];W=Image.new('RGB',(9*204,2*384),'white')
    for j,l in enumerate(('de','en')):
        for i,x in enumerate(n):W.paste(Image.open(f'raw/{l}_{x}.png').convert('RGB').resize((200,373)),(i*204,j*384))
    W.save('sheet.png')
