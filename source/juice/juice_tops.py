# يبني «عصاير تيتا» جوّا توبس من اللعبة المستقلة teta/ (قراءة فقط، ما بيلمسها) ← modules/juice.js + modules/juice2/img
# اللعب من جوّا بس: بلا مزرعة ولا إعلانات ولا دولاب ولا هدية ولا تحدّي، وشاشة البداية هي القديمة تبع توبس. العملات والمرحلة والنقاط واللغة والصوت من توبس. بعد البناء: كبّر v تبع juice بـ config.json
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
P('if(HOST){S={lvl:PL.juiceLvl||1,coins:PL.coins||0,snd:HOST.sound()}}','if(HOST)S=Object.assign(S,PL.jz||{},{mus:false,lvl:PL.juiceLvl||1,coins:PL.coins||0,snd:HOST.sound(),tutF:1})')
P('PL.juiceLvl=S.lvl;PL.coins=S.coins;','PL.juiceLvl=S.lvl;PL.coins=S.coins;PL.jz={stars:S.stars,fr:S.fr,wins:S.wins};')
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
# بلا مقدّمة: دغري على شاشة البداية
C('<div id="intro">','<section id="start"','')
C('{const box=$("#intro")','}</script>','PRE.forEach(n=>{new Image().src="img/"+n+".webp"});toStart();\n')
P('"teta_bg","ui_panel","ui_ribbon","ui_coin"','"teta_jug","logo_badge","ui_panel","ui_coin"')
# شاشة البداية القديمة (الأزرار الملغية بتضل مخفية لأن الكود بيربطها)
i=s.index('<section id="start"');j=s.index('</section>',i);old=s[i:j]
keep=''.join(f'<button id="{k}"><span></span></button>' for k in('setBtn','wheelBtn','giftBtn','farmBtn','dailyBtn'))+'<i id="dailyOk"></i><i id="giftTxt"></i><i id="floaty"></i><i id="ssnow"></i>'
s=s[:i]+"""<section id="start" class="scr">
  <div class="logo"><img src="img/logo_badge.webp" alt=""><div class="ttl nm"></div></div>
  <div class="osub" id="osub"></div>
  <img class="oteta" src="img/teta_jug.webp" alt="">
  <div id="playBox"><button class="obig" id="playBtn" data-t="play">العب</button><span class="olv" id="startLv"></span></div>
  <div class="ocoin"><img src="img/i_coin.webp" alt=""><b class="cn">0</b></div>
  <button class="oclose" id="closeBtn" aria-label="خروج"><img src="img/b_home.webp" alt=""></button>
  <div hidden style="display:none!important">"""+keep+'</div>\n'+s[j:]
P('function startExtras(){','function startExtras(){$("#osub").textContent=TXT.start[0];return;')
P('function toStart(){','function toStart(){stage.style.setProperty("--g1","#4fa6ec");stage.style.setProperty("--g2","#1d4fae");')
P('function showScr(id){','function showScr(id){stage.classList.toggle("bright",id==="start");')
s=s.replace('</head><body>',"""<style>:root{--navy:#1e2a5a}
#start{display:flex;flex-direction:column;align-items:center;background:none!important}
#start .logo{position:relative;width:min(84%,400px);margin-top:max(9vh,calc(var(--sa) + 50px));animation:float 3.2s ease-in-out infinite}
#start .logo img{width:100%;display:block;filter:drop-shadow(0 10px 14px rgba(30,42,90,.25))}
#start .ttl{position:absolute;left:14%;right:14%;top:60.5%;transform:translateY(-50%);text-align:center;font-weight:800;font-size:clamp(30px,10vw,48px);line-height:1;color:var(--navy);text-shadow:0 2px 0 #fff}
[dir=ltr] #start .ttl{font-size:clamp(20px,6.8vw,33px)}
.osub{margin:4px 18px 0;text-align:center;font-weight:700;font-size:clamp(17px,4.6vw,21px);color:var(--navy);background:rgba(255,255,255,.75);border:2px solid var(--navy);border-radius:999px;padding:2px 18px}
.oteta{position:absolute;left:-2%;bottom:6%;height:min(36%,330px);animation:sway 3s ease-in-out infinite;transform-origin:50% 100%}
#playBox{position:absolute;right:4%;bottom:12%;display:flex;flex-direction:column;align-items:center;gap:10px}
.obig{font-weight:800;font-size:30px;line-height:1;background:linear-gradient(#ffe46b,#ffd23c 45%,#ffb703);border:3px solid var(--navy);border-radius:22px;padding:16px 38px 18px;box-shadow:0 6px 0 var(--navy),inset 0 -6px 0 rgba(224,120,0,.35),inset 0 4px 0 rgba(255,255,255,.6);color:var(--navy);animation:pulse 1.6s ease-in-out infinite}
.olv{font-weight:800;font-size:18px;color:var(--navy);background:#fff;border:2px solid var(--navy);border-radius:999px;padding:0 16px}
.ocoin{position:absolute;top:max(26px,calc(var(--sa) + 12px));left:12px;display:flex;align-items:center;gap:4px;background:rgba(255,255,255,.92);border:2px solid var(--navy);border-radius:999px;padding:0 12px 0 4px;height:40px;font-weight:800;font-size:20px;color:var(--navy);direction:ltr}.ocoin img{width:30px}
.oclose{position:absolute;top:max(22px,calc(var(--sa) + 8px));right:12px;width:48px;height:48px}.oclose img{width:100%;display:block}
[dir=ltr] .ocoin{left:auto;right:12px}[dir=ltr] .oclose{right:auto;left:12px}
</style></head><body>""",1)
P('fetch("sfx/"+n+".mp3")','fetch("sfx/"+n+".mp3?v=1")')
# الصور المستعملة بس
D=R+'modules/juice2/';shutil.rmtree(D,ignore_errors=True);os.makedirs(D+'img');os.makedirs(D+'sfx')
no=re.compile(r'^(big_|wh_|pz_|in_|word_|logo_game|teta_bg|btn_(gear|mus|vib|daily|gift|wheel)|it_|land_|pl_|big_farm|big_order|t_basket|fr_big|pz_seeds|btn_(farm|order|priv|lang)|in_tops|word_(tr|fr)|tops_logo)')
for f in sorted(os.listdir(A+'img')):
    if not no.match(f):shutil.copy(A+'img/'+f,D+'img/'+f)
for f in('logo_badge','teta_jug','b_home','i_coin'):shutil.copy(R+'modules/juice/img/'+f+'.webp',D+'img/')
s=re.sub(r'(<img[^>]*?) src="img/([\w]+\.webp)"',lambda m:m[0] if os.path.exists(D+'img/'+m[2]) else m[1],s)
s=re.sub(r'url\(img/([\w]+\.webp)\)',lambda m:m[0] if os.path.exists(D+'img/'+m[1]) else 'none',s)
s=s.replace('"btn_gear",','').replace('"btn_snd","btn_snd_off",','')
open('/tmp/juice_tops.html','w',encoding='utf8').write(s)
for f in os.listdir(A+'sfx'):shutil.copy(A+'sfx/'+f,D+'sfx/'+f)
open(R+'modules/juice.js','w',encoding='utf8').write('''/* عصاير تيتا 🧃 جوّا توبس (تُحمَّل أونلاين) — مبنية من اللعبة المستقلة بـ source/juice/juice_tops.py، لا تعدّلها بإيدك
   بتستعمل عملات اللاعب ومرحلته (players[cur].juiceLvl) وباقي تقدّمه بـ players[cur].jz */
(function(){
const BASE=LV_BASE+"modules/juice2/";
const HTML='''+json.dumps(s,ensure_ascii=False)+''';
function open(){
 let w=document.getElementById("jzWrap");if(w)w.remove();
 w=document.createElement("div");w.id="jzWrap";w.style.cssText="position:fixed;inset:0;z-index:60;background:#170a3d";
 const f=document.createElement("iframe");f.title=(window.tL||String)("عصاير تيتا");f.style.cssText="width:100%;height:100%;border:0;display:block";
 f.srcdoc=HTML.replace(/(["'(`])(img|sfx)\\//g,"$1"+BASE+"$2/").replace(/url\\(fonts\\//g,"url(").replace(/\\.webp/g,".webp?v=1");
 w.appendChild(f);document.body.appendChild(w);
}
function off(){const w=document.getElementById("jzWrap");if(w)w.remove();}
window.JZhost={player:()=>players[cur],save:()=>persist(),music:()=>!!opts.music,
 sound:v=>{if(v!==undefined){opts.sound=!!v;persist()}return!!opts.sound},
 points:n=>{const p=players[cur];if(!p)return;try{if(typeof syncWeek==="function")syncWeek(p)}catch(e){}p.pts=(p.pts||0)+n;p.wp=(p.wp||0)+n;persist()},
 close:()=>window.JZclose()};
window.JZclose=function(){off();if(window.curScr!=="home")go("home");else try{go("home")}catch(e){}};
if(!window.__jzGo){window.__jzGo=1;const g=window.go;window.go=function(id){if(id!=="xmod")off();return g.apply(this,arguments)}}
TOPS.section("juice",open);
})();
''')
