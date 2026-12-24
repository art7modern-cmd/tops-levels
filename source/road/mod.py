# يحوّل source/road/road.html لقسم أونلاين modules/road.js
import json
R='/home/claude/tops-levels/'
h=open(R+'source/road/road.html',encoding='utf8').read().replace('url(FONTURL)','url(BalooBhaijaan2-Bold.ttf)').replace('env(safe-area-inset-top,0px)','max(env(safe-area-inset-top,0px),32px)')
open(R+'modules/road.js','w',encoding='utf8').write('''/* طريق ألغاز عيلتنا (يُحمَّل أونلاين). المصدر source/road/road.html والبناء mod.py */
(function(){
const BASE=LV_BASE+"modules/road/";
const HTML='''+json.dumps(h,ensure_ascii=False)+''';
let bk=0;
function off(){const w=document.getElementById("rdWrap");if(w)w.remove()}
function open(){off();const a=document.getElementById("app")||document.body,m=document.getElementById("modal"),w=document.createElement("div");w.id="rdWrap";
 const z=m&&parseInt(getComputedStyle(m).zIndex)||20;w.style.cssText="position:absolute;inset:0;z-index:"+(z-1)+";background:#8cc455";
 const f=document.createElement("iframe");f.title="طريق الألغاز";f.style.cssText="width:100%;height:100%;border:0;display:block";
 f.srcdoc=HTML.replace(/(["(`'])img\\//g,"$1"+BASE).replace(/\\.webp/g,".webp?v=2");w.appendChild(f);a.appendChild(w)}
const P=()=>players[cur]||{};
window.RDhost={get lang(){return window.LANG||"ar"},sound:()=>!!opts.sound,get:()=>P().rd?JSON.parse(JSON.stringify(P().rd)):null,set:s=>{P().rd=JSON.parse(JSON.stringify(s));persist()},
 coins:()=>P().coins||0,add:n=>{const p=P();p.coins=Math.max(0,(p.coins||0)+n);persist()},
 pts:n=>{const p=P();try{syncWeek(p)}catch(e){}p.stars=(p.stars||0)+n;p.pts=(p.pts||0)+10+n*5;p.wp=(p.wp||0)+10+n*5;persist()},
 av:()=>new URL("p_"+(P().av||"tops")+".webp",location.href).href,cstar:id=>starsOf("g4:"+id),
 get cs(){return CASES.filter(c=>c.id&&BUILD[c.id]).map(c=>[c.id,c.e,c.t])},
 close:()=>go("home"),back:()=>{const b=bk;bk=0;return b},play:id=>setTimeout(()=>{bk=1;off();startCase(CASES.findIndex(c=>c.id===id))},0)};
if(!window.__rdGo){window.__rdGo=1;const g=window.go,b=window.goBack,cw=window.caseWin;
 window.go=function(id){if(id!=="xmod")off();return g.apply(this,arguments)};
 window.goBack=function(){const w=document.querySelector("#rdWrap iframe"),m=document.getElementById("modal");if(w&&!(m&&m.classList.contains("on"))){try{if(w.contentWindow.RDback())return}catch(e){}}return b.apply(this,arguments)};
 /* بعد ما يحل لغز عيلة: زر واحد بيرجّع عالطريق */
 if(cw)window.caseWin=function(){const r=cw.apply(this,arguments);setTimeout(()=>{try{const mc=document.getElementById("mc");mc.querySelectorAll("button").forEach(x=>{const o=x.getAttribute("onclick")||"";if(/startCase|unlockAsk/.test(o))x.remove()});mc.querySelectorAll("p").forEach(x=>{if(x.textContent.includes("🔒"))x.remove()});const k=[...mc.querySelectorAll("button")].find(x=>/go\\('g4'\\)/.test(x.getAttribute("onclick")||""));if(k){k.className="btn";k.textContent={ar:"التالي",en:"Next",de:"Weiter"}[window.LANG||"ar"]}}catch(e){}},1600);return r}}
TOPS.section("road",open);
})();
''')
