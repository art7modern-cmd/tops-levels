import sys
def patch(s, site=False):
    def R(a,b):
        nonlocal s
        assert s.count(a)==1, ("missing/dup", a[:70]); s=s.replace(a,b)
    R('const pick=(a,R)=>a[Math.floor(R()*a.length)];',
      'const pick=(a,R)=>a[Math.floor(R()*a.length)];\n/* ---------- weekly case (matches the week\'s Instagram reel) ---------- */\n'
      'const WEEK={id:"w1",L:14,salt:0,story:{room:"salon",owner:2,title:"مزهرية تيتا 🏺",intro:"انكسرت مزهرية تيتا المفضّلة في الصالون! 😱🏺 كل واحد يقول أين كان. ضع كل شخص في غرفته، ثم اكتشف الفاعل.",q:"من كسر مزهرية تيتا؟ 🏺"}};\n'
      'let FORCE=null,WMODE=false;\n'
      'function makeWeek(){FORCE=WEEK.story;let lv=null;for(let s=WEEK.salt;s<WEEK.salt+40&&!lv;s++)lv=makeLevel(WEEK.L,s);FORCE=null;if(lv)lv.week=1;return lv}')
    R('story=pick(HOUSE,R);S=sceneHouse','story=FORCE||pick(HOUSE,R);S=sceneHouse')
    R('<div id="fx"></div>','<div class="ov" id="weekOv"><div class="card"><div class="big">⭐</div><h2>قضية الأسبوع</h2><p>مزهرية تيتا انكسرت! 🏺<br>القضية من فيديو توبس الجديد… هل تقدر تحلّها؟</p><button class="btn g" id="wkGo">حلّ القضية 🕵️</button><br><button class="btn" id="wkSkip">متابعة المراحل ◀</button></div></div>\n<div id="fx"></div>')
    R('const ST=HOST?{lvl:PL.casesLvl||1,coins:PL.coins||0}:Object.assign({lvl:1,coins:100},store.get());',
      'const ST=HOST?{lvl:PL.casesLvl||1,coins:PL.coins||0,wk:PL.casesWk||""}:Object.assign({lvl:1,coins:100,wk:""},store.get());')
    R('PL.casesLvl=ST.lvl;PL.coins=ST.coins;','PL.casesLvl=ST.lvl;PL.coins=ST.coins;PL.casesWk=ST.wk;')
    R(' G=makeLevel(L,salt);G.hearts=3;',' G=WMODE?makeWeek():makeLevel(L,salt);G.hearts=3;')
    R(' $("#lvl").innerHTML=`المرحلة ${L}<small>${G.title}</small>`;',' const LT2=WMODE?"⭐ قضية الأسبوع":`المرحلة ${L}`;$("#lvl").innerHTML=`${LT2}<small>${G.title}</small>`;')
    R(' const b=$("#banner");b.innerHTML=`المرحلة ${L}<small>${G.title}</small>`;',' const b=$("#banner");b.innerHTML=`${LT2}<small>${G.title}</small>`;')
    R('ST.coins+=gain;ST.lvl=G.L+1;saveST();','ST.coins+=gain;if(G.week)ST.wk=WEEK.id;else ST.lvl=G.L+1;saveST();')
    R('"حُلّت القضية! 🕵️":"الجميع سعيد بمكانه! 😄"}<br>+${gain} 🪙`;$("#winOv")','"حُلّت القضية! 🕵️":"الجميع سعيد بمكانه! 😄"}${G.week?"<br>⭐ برافو! حلّيت قضية الأسبوع":""}<br>+${gain} 🪙`;$("#winOv")')
    R('$("#nextBtn").onclick=()=>{$("#winOv").classList.remove("on");salt=0;start(ST.lvl)};','$("#nextBtn").onclick=()=>{$("#winOv").classList.remove("on");salt=0;WMODE=false;start(ST.lvl)};')
    R('saveST();start(ST.lvl);','$("#wkGo").onclick=()=>{$("#weekOv").classList.remove("on");WMODE=true;start(WEEK.L)};\n$("#wkSkip").onclick=()=>{$("#weekOv").classList.remove("on");WMODE=false;start(ST.lvl)};\nsaveST();if(ST.wk!==WEEK.id)$("#weekOv").classList.add("on");else start(ST.lvl);')
    R('window.__fam={get G(){return G},makeLevel,start,ST,levelSpec};','window.__fam={get G(){return G},makeLevel,start,ST,levelSpec,makeWeek,WEEK};')
    if site: R('function start(L){if(window.__gate&&window.__gate(L))return;','function start(L){if(!WMODE&&window.__gate&&window.__gate(L))return;')
    return s
if __name__=="__main__":
    a=patch(open('/tmp/cases_inner.html',encoding='utf-8').read()); open('inner.html','w',encoding='utf-8').write(a)
    b=patch(open('/tmp/cases_site.html',encoding='utf-8').read(),site=True); open('site.html','w',encoding='utf-8').write(b)
    print('ok')
