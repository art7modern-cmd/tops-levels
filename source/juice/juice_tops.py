# يبني «عصاير تيتا» جوّا توبس من اللعبة المستقلة teta/ (قراءة فقط، ما بيلمسها) ← modules/juice.js + modules/juice2/img
# بلا مزرعة ولا إعلانات. العملات والمرحلة والنقاط واللغة والصوت من توبس. بعد البناء: كبّر v تبع juice بـ config.json
import json,re,os,shutil
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))+'/';A=R+'teta/android/app/src/main/assets/'
s=open(A+'index.html',encoding='utf8').read()
def P(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]);s=s.replace(a,b)
def C(a,b,to):   # من a لحد b (بلا b)
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+to+s[j:]
P('--sa:env(safe-area-inset-top,0px)','--sa:max(env(safe-area-inset-top,0px),32px)')
# اللغة والحفظ
C('let LANG=(()=>{','\n','let LANG=(()=>{let l="ar";try{l=window.parent.LANG||"ar"}catch(e){}return LANGS.includes(l)?l:"en"})();')
P('if(HOST){S={lvl:PL.juiceLvl||1,coins:PL.coins||0,snd:HOST.sound()}}','if(HOST)S=Object.assign(S,{mus:HOST.music()},PL.jz||{},{lvl:PL.juiceLvl||1,coins:PL.coins||0,snd:HOST.sound(),tutF:1})')
P('PL.juiceLvl=S.lvl;PL.coins=S.coins;','PL.juiceLvl=S.lvl;PL.coins=S.coins;PL.jz={stars:S.stars,daily:S.daily,gift:S.gift,spin:S.spin,fr:S.fr,wins:S.wins,vib:S.vib,mus:S.mus};')
P('if(LANGS.includes(S.lang))LANG=S.lang;','')
C('// test build only','let packing=false','')
# زر الخروج لتوبس
P('<button class="ib" id="setBtn"','<button class="ib" id="closeBtn" aria-label="خروج"><img src="img/btn_home.webp" alt=""></button><button class="ib" id="setBtn"')
P('cb.hidden=false;','')
# بلا إعلانات: إذا ما في عملات منقول هيك
P('function offer(k){','function offer(k){toast(fstr("poor"));SND.bad();return;')
P('id="tLang"','id="tLang" hidden');P('id="tPriv"','id="tPriv" hidden')
# بلا مزرعة: لا بذور ولا مخزن
P('["seeds",1,"pz_seeds",18]','["coins",15,"pz_coins",18]');P('["seeds",2,"pz_seeds",6]','["coins",50,"pz_chest",6]')
P('G.st.forEach(b=>{if(full(b))S.stock[b[0]]=(S.stock[b[0]]||0)+1});','')
C('  const tag=document.createElement("div");tag.className="ptag"','  await box.animate([{transform:"none",opacity:1}','  SND.done();await wait(500);\n')
s=s.replace('</style></head><body>','#farmBtn,#tLang,#tPriv{display:none!important}#start .top .ib+.ib{margin-inline-start:4px}</style></head><body>',1)
P('{ar:"رتّب وازرع",en:"Sort & Farm",de:"Sortier & Ernte",','{ar:"كل قارورة بلون واحد!",en:"One colour per bottle!",de:"Jede Flasche eine Farbe!",')
# مقدّمة أقصر: بلا شعار TOPS (اللاعب أصلًا جوّا توبس)
P('at=(ms,f)=>timers.push(setTimeout(f,ms));','at=(ms,f)=>timers.push(setTimeout(f,Math.max(0,ms-1500)*.85));');P('  anim("inTops",[{opacity:0,transform:"translateY(-50%) scale(.75)"}','  if(0)anim("inTops",[{opacity:0,transform:"translateY(-50%) scale(.75)"}');P('at(1350,()=>anim("inTops"','if(0)at(1350,()=>anim("inTops"')
P('(performance.now()-T0-1300)/4200','(performance.now()-T0)/3300');P('performance.now()-T0>700','performance.now()-T0>250')
P('fetch("sfx/"+n+".mp3")','fetch("sfx/"+n+".mp3?v=1")')
for a,b in [('in_tops','in_drop'),('big_farm','big_daily'),('big_order','big_daily'),('btn_lang','btn_snd'),('btn_priv','btn_snd'),('btn_farm','btn_snd'),('pz_seeds','pz_coins'),('fr_big','big_gift'),('t_basket','big_gift')]:s=s.replace('img/'+a+'.webp','img/'+b+'.webp')
open('/tmp/juice_tops.html','w',encoding='utf8').write(s)
# الصور المستعملة بس
D=R+'modules/juice2/';shutil.rmtree(D,ignore_errors=True);os.makedirs(D+'img');os.makedirs(D+'sfx')
no=re.compile(r'^(it_|land_|pl_|big_farm|big_order|t_basket|fr_big|pz_seeds|btn_(farm|order|priv|lang)|in_tops|word_(tr|fr)|tops_logo)')
for f in sorted(os.listdir(A+'img')):
    if not no.match(f):shutil.copy(A+'img/'+f,D+'img/'+f)
for f in os.listdir(A+'sfx'):shutil.copy(A+'sfx/'+f,D+'sfx/'+f)
open(R+'modules/juice.js','w',encoding='utf8').write('''/* عصاير تيتا 🧃 جوّا توبس (تُحمَّل أونلاين) — مبنية من اللعبة المستقلة بـ source/juice/juice_tops.py، لا تعدّلها بإيدك
   بتستعمل عملات اللاعب ومرحلته (players[cur].juiceLvl) وباقي تقدّمه بـ players[cur].jz */
(function(){
const BASE=LV_BASE+"modules/juice2/";
const HTML='''+json.dumps(s,ensure_ascii=False)+''';
let ms=null;
function open(){
 let w=document.getElementById("jzWrap");if(w)w.remove();
 if(!ms){ms=window.musicStart;window.musicStart=function(){}}try{musicStop()}catch(e){}
 w=document.createElement("div");w.id="jzWrap";w.style.cssText="position:fixed;inset:0;z-index:60;background:#170a3d";
 const f=document.createElement("iframe");f.title=(window.tL||String)("عصاير تيتا");f.style.cssText="width:100%;height:100%;border:0;display:block";
 f.srcdoc=HTML.replace(/(["'(`])(img|sfx)\\//g,"$1"+BASE+"$2/").replace(/url\\(fonts\\//g,"url(").replace(/\\.webp/g,".webp?v=1");
 w.appendChild(f);document.body.appendChild(w);
}
function off(){const w=document.getElementById("jzWrap");if(w)w.remove();if(ms){window.musicStart=ms;ms=null;try{musicStart()}catch(e){}}}
window.JZhost={player:()=>players[cur],save:()=>persist(),music:()=>!!opts.music,
 sound:v=>{if(v!==undefined){opts.sound=!!v;persist()}return!!opts.sound},
 points:n=>{const p=players[cur];if(!p)return;try{if(typeof syncWeek==="function")syncWeek(p)}catch(e){}p.pts=(p.pts||0)+n;p.wp=(p.wp||0)+n;persist()},
 close:()=>window.JZclose()};
window.JZclose=function(){off();if(window.curScr!=="home")go("home");else try{go("home")}catch(e){}};
if(!window.__jzGo){window.__jzGo=1;const g=window.go;window.go=function(id){if(id!=="xmod")off();return g.apply(this,arguments)}}
TOPS.section("juice",open);
})();
''')
