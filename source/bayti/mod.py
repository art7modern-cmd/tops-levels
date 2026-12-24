# يحوّل source/bayti/game.html لقسم أونلاين modules/bayti.js
import json,sys,os
R='/home/claude/tops-levels/';src=R+'source/bayti/game.html'
h=open(src,encoding='utf8').read().replace('url(FONTURL)','url(BalooBhaijaan2-Bold.ttf)').replace('env(safe-area-inset-top,0px)','max(env(safe-area-inset-top,0px),32px)')
open(R+'modules/bayti.js','w',encoding='utf8').write('''/* بيتي 🏡: البيت والحديقة (يُحمَّل أونلاين). المصدر source/bayti/game.html والبناء mod.py */
(function(){
const BASE=LV_BASE+"modules/bayti/";
const HTML='''+json.dumps(h,ensure_ascii=False)+''';
let from=0;
function off(){const w=document.getElementById("byWrap");if(w)w.remove()}
function open(){off();from=0;
 const a=document.getElementById("app")||document.body,m=document.getElementById("modal"),w=document.createElement("div");w.id="byWrap";
 const z=m&&parseInt(getComputedStyle(m).zIndex)||20;w.style.cssText="position:absolute;inset:0;z-index:"+(z-1)+";background:#79bf3b";
 const f=document.createElement("iframe");f.title="بيتي";f.style.cssText="width:100%;height:100%;border:0;display:block";
 f.srcdoc=HTML.replace(/(["(`'])img\\//g,"$1"+BASE).replace(/\\.webp/g,".webp?v=2").replace(/("|')(b_home|b_back|i_coin)/g,"$1$2");
 w.appendChild(f);a.appendChild(w)}
const P=()=>players[cur]||{};
window.BYhost={lang:window.LANG||"ar",sound:()=>!!opts.sound,get:()=>P().by?JSON.parse(JSON.stringify(P().by)):null,set:s=>{P().by=JSON.parse(JSON.stringify(s));persist()},
 coins:()=>P().coins||0,add:n=>{const p=P();p.coins=Math.max(0,(p.coins||0)+n);persist()},
 close:()=>go("home"),open:k=>{if(k==="liv"){showMsg();return}if(k==="yt"){openUrl(LINKS.yt);return}from=1;if(k==="lib")openMak();else if(k==="kit"){tap();go("kitchen")}}};
if(!window.__byGo){window.__byGo=1;const g=window.go,b=window.goBack;
 window.go=function(id){if(id==="home"&&from&&(window.curScr==="mak"||window.curScr==="kitchen")){from=0;return soonTap("bayti")}
  if(id!=="xmod")off();if(!/^(mak|kitchen|recipe|xmod)$/.test(id))from=0;return g.apply(this,arguments)};
 window.goBack=function(){const w=document.querySelector("#byWrap iframe"),m=document.getElementById("modal");if(w&&!(m&&m.classList.contains("on"))){try{if(w.contentWindow.BYback())return}catch(e){}}return b.apply(this,arguments)}}
TOPS.section("bayti",open);
})();
''')
