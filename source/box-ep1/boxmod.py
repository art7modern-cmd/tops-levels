# يحوّل box/index.html لقسم أونلاين modules/box.js
import json,shutil,os
R='/home/claude/tops-levels/';h=open('/home/claude/w/box/index.html',encoding='utf8').read().replace('env(safe-area-inset-top,0px)','max(env(safe-area-inset-top,0px),32px)')
os.makedirs(R+'modules/box/img',exist_ok=True)
for f in os.listdir('/home/claude/w/box/img'):shutil.copy('/home/claude/w/box/img/'+f,R+'modules/box/img/'+f)
open(R+'modules/box.js','w',encoding='utf8').write('''/* سرّ الصندوق 📦 — لغز تشويق بحلقات (يُحمَّل أونلاين). المصدر source/box-ep1/index.html، والبناء boxmod.py */
(function(){
const BASE=LV_BASE+"modules/box/";
const HTML='''+json.dumps(h,ensure_ascii=False)+''';
let ms=null;
function open(){
 let w=document.getElementById("bxWrap");if(w)w.remove();
 if(!ms){ms=window.musicStart;window.musicStart=function(){}}try{musicStop()}catch(e){}
 w=document.createElement("div");w.id="bxWrap";w.style.cssText="position:fixed;inset:0;z-index:60;background:#050817";
 const f=document.createElement("iframe");f.title="سرّ الصندوق";f.style.cssText="width:100%;height:100%;border:0;display:block";
 f.srcdoc=HTML.replace(/(["(`'])img\\//g,"$1"+BASE+"img/").replace(/\\.webp/g,".webp?v=2");
 w.appendChild(f);document.body.appendChild(w);
}
function off(){const w=document.getElementById("bxWrap");if(w)w.remove();if(ms){window.musicStart=ms;ms=null;try{musicStart()}catch(e){}}}
window.BXhost={sound:()=>!!opts.sound,again:()=>open(),
 close:()=>{off();try{go("home")}catch(e){}},
 prog:()=>{const p=players[cur]||{};return Math.max(p.boxp||0,p.box1?1:0)},
 win:(sec,ep)=>{const p=players[cur];ep=ep||1;if(!p||Math.max(p.boxp||0,p.box1?1:0)>=ep)return 0;p.boxp=ep;const c=sec?80:50;p.coins=(p.coins||0)+c;try{if(typeof syncWeek==="function")syncWeek(p)}catch(e){}p.pts=(p.pts||0)+30;p.wp=(p.wp||0)+30;persist();return c}};
if(!window.__bxGo){window.__bxGo=1;const g=window.go;window.go=function(id){if(id!=="xmod")off();return g.apply(this,arguments)}}
TOPS.section("box",open);
})();
''')
