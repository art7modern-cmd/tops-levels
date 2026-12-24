/* ===== لغات التطبيق: العربي هو الأساس، والترجمات هنا =====
   المفتاح هو النص العربي نفسه؛ بالعربي ترجع tL النص كما هو. {0} {1} = قيم متغيّرة */
const jGet=k=>{try{return JSON.parse(localStorage.getItem(k)||"null")}catch(e){return null}};
/* لغات زيادة أونلاين: config.json ← "langs":{"tr":{"n":"Türkçe","p":"lang/tr.json","v":1}} */
const LANGN=Object.assign({ar:"العربية",en:"English",de:"Deutsch"},jGet("tops_langs")||{});
const LANGS=Object.keys(LANGN);
const LANG=(()=>{const s=jGet("tops_players")||{},o=s.opts||{};
  if(LANGS.includes(o.lang))return o.lang;if((s.players||[]).length)return"ar"; /* اللاعبون القدامى يبقون على العربي */
  const l=String(navigator.language||"en").slice(0,2).toLowerCase();return LANGS.includes(l)?l:"en"})();
window.LANG=LANG;window.APPV=8; /* رقم النسخة: لتنبيه التحديث (رقعة ١١) */
/* ===== باب الترجمة الأونلاين =====
   ملف lang/<لغة>.json بالمستودع: {"v":1,"t":{"النص العربي":"translation"},"data":{"Q2":[…],"E3":{…},"MSGS":[…],"RECIPES":[…]},
   "show":["g2","g3","msgs","kitchen","mak"],"hide":[],"css":"…","js":"…"}
   يُحفظ على الجوال ويعمل بلا نت. رقمه v بملف config.json ضمن "langs". */
const PACK=LANG==="ar"?{}:(jGet("tops_lang_"+LANG)||{});
for(const k in PACK.t||{})(I18N[k]=I18N[k]||{})[LANG]=PACK.t[k];
const LD=(n,v)=>PACK.data&&PACK.data[n]||LANG!=="ar"&&(LANGDATA[LANG]||LANGDATA.en)[n]||v;
const xL=x=>x[LANG]||(LANG==="ar"?null:x.en); /* النسخة 7: لازم "ar" جنب "en" بـ config.json، لأنها كانت ترجع الإنجليزي للعربي */
const SECS=["g2","g3"]; /* الأقسام المترجمة داخل التطبيق نفسه */
const hasSec=s=>LANG==="ar"||SECS.concat(PACK.show||[]).includes(s)&&!(PACK.hide||[]).includes(s);
async function langSync(c){const nt=c.notif&&c.notif[LANG];if(inApp())aiSend("notifmsgs:"+JSON.stringify(nt||{})); /* config.json ← "notif":{"ar":{"title":"…","msgs":["…"]}} */
  const L=c.langs||{};const n={};for(const k in L)if(L[k].n)n[k]=L[k].n;try{localStorage.setItem("tops_langs",JSON.stringify(n))}catch(e){}
  /* لغة جديدة نزلت أونلاين وهي لغة الجوال، واللاعب ما اختار لغة بنفسه: نفتح عليها */
  const nl=String(navigator.language||"").slice(0,2).toLowerCase();if(opts.langA&&LANG==="en"&&nl!=="en"&&n[nl]){opts.lang=nl;persist();const s=document.getElementById("splash");if(s&&s.classList.contains("on"))location.reload();return}
  const me=L[LANG];if(LANG==="ar"||!me||!me.p||(PACK.v||0)===me.v)return;
  try{const r=await fetch(LV_BASE+me.p+"?v="+me.v);if(!r.ok)return;const j=await r.json();j.v=me.v;localStorage.setItem("tops_lang_"+LANG,JSON.stringify(j));
    /* إذا اللاعب لسا بشاشة البداية نفتح الترجمة فورًا، وإلا بالفتح الجاي */
    const sp=document.getElementById("splash");if(sp&&sp.classList.contains("on"))location.reload()}catch(e){}}
function tL(k,...a){const d=LANG==="ar"?null:I18N[k];let v=d?(d[LANG]||d.en||k):k;return a.length?v.replace(/\{(\d)\}/g,(m,i)=>i in a?a[i]:m):v}
const UP=s=>LANG==="ar"?s:s.toUpperCase();
function setLang(l){const same=l===LANG;opts.lang=l;opts.langA=0;opts.langPick=1;persist();if(same)closeM();else location.reload()}
/* أول فتحة للاعب جديد: يختار لغته بنفسه */
function langFirst(){if(players.length||opts.langPick||/topstobe\.com$/.test(location.hostname))return;const w=setInterval(()=>{const s=document.getElementById("splash");if(!s||!s.classList.contains("on"))return clearInterval(w);if(s.classList.contains("ready")){clearInterval(w);langAsk(1)}},200)}
function langAsk(first){tap();modal(`<h2>🌐 ${first?tL("اختر لغتك"):tL("اللغة")}</h2>`+Object.entries(LANGN).map(([k,n])=>`<button class="btn ${k===LANG?"green":"white"}" style="width:100%;margin-top:8px" onclick="setLang('${k}')">${n}${k===LANG?" ✓":""}</button>`).join(""))}
/* يترجم النصوص المكتوبة داخل الصفحة نفسها */
function applyLang(root){if(LANG==="ar")return;document.title=tL("ألغاز توبس");const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;
  while(n=w.nextNode()){const p=n.parentNode.nodeName;if(p==="SCRIPT"||p==="STYLE")continue;const s=n.nodeValue.trim();if(s&&I18N[s])n.nodeValue=n.nodeValue.replace(s,()=>tL(s))}
  root.querySelectorAll("[placeholder],[aria-label],[alt],[title]").forEach(e=>["placeholder","aria-label","alt","title"].forEach(a=>{const v=e.getAttribute(a);if(v&&I18N[v])e.setAttribute(a,tL(v))}))}
(function(){const d=document.documentElement;d.lang=LANG;d.dir=LANG==="ar"||PACK.dir==="rtl"?"rtl":"ltr";["g2","g3","msgs","kitchen","mak"].forEach(s=>{if(hasSec(s))d.classList.add("has-"+s)});if(PACK.css){const e=document.createElement("style");e.textContent=PACK.css;addEventListener("DOMContentLoaded",()=>document.head.appendChild(e))}
 if(PACK.js)addEventListener("load",()=>{try{new Function(PACK.js)()}catch(e){console.warn("lang js",e)}});})();
