# يحوّل source/fokha/fokha.html لقسم أونلاين modules/fokha.js
import json
from pathlib import Path
R=Path(__file__).resolve().parents[2]
h=(R/'source/fokha/fokha.html').read_text(encoding='utf8').replace('env(safe-area-inset-top,0px)','max(env(safe-area-inset-top,0px),32px)')
(R/'modules/fokha.js').write_text('''/* لعبة «فُكّها!» 🔩 (تُحمَّل أونلاين من الألعاب السريعة). المصدر source/fokha/fokha.html والبناء mod.py */
(function(){
const HTML='''+json.dumps(h,ensure_ascii=False).replace('</script','<\\/script')+''';
function off(){const w=document.getElementById("fkWrap");if(w)w.remove()}
function open(){off();const a=document.getElementById("app")||document.body,m=document.getElementById("modal"),w=document.createElement("div");w.id="fkWrap";
 const z=m&&parseInt(getComputedStyle(m).zIndex)||20;w.style.cssText="position:absolute;inset:0;z-index:"+(z-1)+";background:#efd3d6";
 const f=document.createElement("iframe");f.title="فُكّها!";f.style.cssText="width:100%;height:100%;border:0;display:block";f.srcdoc=HTML;w.appendChild(f);a.appendChild(w)}
const P=()=>players[cur]||{};
window.FKhost={lang:window.LANG||"ar",sound:()=>!!opts.sound,get:()=>P().fk?JSON.parse(JSON.stringify(P().fk)):null,set:s=>{P().fk=JSON.parse(JSON.stringify(s));persist()},
 win:()=>{const p=P();try{syncWeek(p)}catch(e){}p.coins=(p.coins||0)+10;p.pts=(p.pts||0)+15;p.wp=(p.wp||0)+15;persist()},
 close:()=>go("arcade")};
if(!window.__fkGo){window.__fkGo=1;const g=window.go,b=window.goBack;
 window.go=function(id){if(id!=="xmod")off();return g.apply(this,arguments)};
 window.goBack=function(){const w=document.querySelector("#fkWrap iframe"),m=document.getElementById("modal");if(w&&!(m&&m.classList.contains("on"))){try{if(w.contentWindow.FKback())return}catch(e){}return window.go("arcade")}return b.apply(this,arguments)}}
TOPS.section("fokha",open);
})();
''',encoding='utf8')
