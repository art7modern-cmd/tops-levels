/* ======================================================================
   التحكم الأونلاين ✨ — ملف config.json في مستودع tops-levels
   {
     "v": 1,
     "soon": [ {id,e,t,d,c, state:"soon"|"open"|"hide", js:"modules/x.js", v} ],
     "theme": "ramadan" | null,
     "css": "…",            ← تعديل شكل/إخفاء شي معطّل
     "patch": "patch.js", "patchV": 1,   ← رقعة تصليح
     "msg": {id, t, b}       ← رسالة لكل المستخدمين مرة وحدة
   }
   ====================================================================== */
(function(){
const DEF_SOON=[
 {id:"kids",e:"🕌",t:tL("ركن الصغار"),d:tL("الوضوء والصلاة وقصار السور والأدعية"),c:"#4fc3a1,#1e8c6e"},
 {id:"ramadan",e:"🌙",t:tL("رمضان مع توبس"),d:tL("ألغاز وتحديات رمضانية كل يوم"),c:"#8e7cf0,#5b3fc4"},
 {id:"liar",e:"🤥",t:tL("مين الكذّاب؟"),d:tL("لعبة جماعية مع العيلة والأصحاب"),c:"#ff8a65,#e0533a"},
 {id:"online",e:"🌍",t:tL("تحدّى أصحابك"),d:tL("دوري أونلاين مع لاعبين حقيقيين"),c:"#4fb3ff,#1f6fd1"}];
let CFG={soon:DEF_SOON};
try{const c=JSON.parse(localStorage.getItem("tops_cfg")||"null");if(c&&c.soon)CFG=c}catch(e){}
/* ترجمة عناوين الأقسام: من config.json مثل "en":{"t":"…","d":"…"} أو من i18n.js */
const xT=(x,k)=>{k=k||"t";const o=xL(x);return o&&o[k]||tL(x[k]||"")};
window.TOPS=window.TOPS||{};window.TOPS.has=id=>LANG==="ar"||(CFG.soon||[]).some(x=>x.id===id&&xL(x));
const MODS={};window.TOPS=window.TOPS||{};
window.TOPS.section=(id,open)=>{MODS[id]=open};

/* ---- شاشة عامة للأقسام الأونلاين ---- */
const S=document.createElement("div");
S.innerHTML=`<section id="xmod" class="screen"><div class="ghead"><div class="xbtn" onclick="tap();go('home')">→</div><div class="big stroke" id="xmodT" style="font-size:26px;flex:1"></div></div><div id="xmodB" style="width:100%;display:flex;flex-direction:column;align-items:center"></div></section>`;
document.body.appendChild(S.firstElementChild);

/* ---- قسم «قريبًا» على الرئيسية ---- */
function drawSoon(){const home=document.getElementById("home");if(!home)return;let box=document.getElementById("soonBox");
 if(!box){box=document.createElement("div");box.id="soonBox";box.className="soonbox";const more=home.querySelector(".more");home.insertBefore(box,more||null)}
 const L=(CFG.soon||[]).filter(x=>x.state!=="hide"&&(LANG==="ar"||x.state!=="open"||xL(x)));if(!L.length){box.innerHTML="";return}
 box.innerHTML=`<div class="sec-t">${tL("✨ قريبًا بالتطبيق")}</div><div class="sgrid">${L.map(x=>`<div class="sc ${x.state==="open"?"op":"lk"}" style="--g:linear-gradient(135deg,${x.c||"#9aa5c4,#6a7395"})" onclick="soonTap('${x.id}')">
  <span class="se">${x.e||"✨"}</span><b>${xT(x)}</b><small>${xT(x,"d")}</small>${x.state==="open"?`<i class="sn">${tL("جديد!</i>")}`:`<i class="sl">${tL("🔒 قريبًا</i>")}`}</div>`).join("")}</div>`}
window.soonTap=async function(id){const x=(CFG.soon||[]).find(z=>z.id===id);if(!x)return;tap();
 if(x.state!=="open"||!x.js){toast(`${tL("{0} قريبًا إن شاء الله ✨",x.e)}`);return}
 try{if(!MODS[id])await loadMod(x);document.getElementById("xmodT").textContent=`${x.e} ${xT(x)}`;const b=document.getElementById("xmodB");b.innerHTML="";go("xmod");MODS[id](b)}
 catch(e){toast(tL("ما قدرنا نفتح القسم… جرّب بعد شوي 🌐"))}};
async function getTxt(path,v){const k="M:"+path;const old=await dbGet(k).catch(()=>null);if(old&&old.v===v)return old.js;
 try{const js=await (await fetch(LV_BASE+path+"?v="+v,{cache:"no-store"})).text();await dbPut(k,{v,js});return js}catch(e){if(old)return old.js;throw e}}
async function loadMod(x){const js=await getTxt(x.js,x.v||1);new Function(js)();if(!MODS[x.id])throw new Error("no module")}

/* ---- الثيم (رمضان…) ---- */
function applyTheme(){document.body.classList.toggle("th-ramadan",CFG.theme==="ramadan");let d=document.getElementById("thdeco");
 if(CFG.theme==="ramadan"){if(!d){d=document.createElement("div");d.id="thdeco";d.innerHTML=`<i style="left:6%">🏮</i><i style="left:30%;animation-delay:.6s">⭐</i><i style="left:55%;animation-delay:1.1s">🌙</i><i style="left:80%;animation-delay:.3s">🏮</i>`;const h=document.getElementById("home");h&&h.prepend(d)}}
 else if(d)d.remove()}
/* ---- CSS ورقعة التصليح ---- */
function applyCss(){let st=document.getElementById("cfgcss");if(!st){st=document.createElement("style");st.id="cfgcss";document.head.appendChild(st)}st.textContent=CFG.css||""}
async function applyPatch(){if(!CFG.patch)return;try{const js=await getTxt(CFG.patch,CFG.patchV||1);new Function(js)()}catch(e){console.warn("patch",e)}}
function maybeMsg(){let m=CFG.msg;if(!m||!m.id)return;if(LANG!=="ar"){if(!xL(m))return;m=Object.assign({},m,xL(m))}if(localStorage.getItem("tops_msg_"+m.id))return;
 const show=()=>{if(window.curScr!=="home"||document.getElementById("modal").classList.contains("on")){setTimeout(show,3000);return}
  localStorage.setItem("tops_msg_"+m.id,"1");modal(`<div style="font-size:50px">${m.e||"📣"}</div><h2>${m.t||""}</h2><p style="font-weight:600;color:#6a7395;margin:6px 0 12px;line-height:1.6">${m.b||""}</p><button class="btn green" style="width:100%" onclick="tap();closeM()">${tL("تمام 👍")}</button>`)};setTimeout(show,2500)}

/* ---- صورة شاشة البداية: عشوائية أو حسب المناسبة ----
   "hero":[{"img":"hero/eid.webp","v":1,"from":"03-20","to":"03-23"},   ← كل سنة (أو "2027-03-20")
           {"img":"hero/tops2.webp","v":1}],                            ← بدون تاريخ = تدخل بالقرعة مع صورة العيلة
   "heroKeep":false  ← (اختياري) لإخراج صورة العيلة الأصلية من القرعة */
function heroOn(h){if(!h.from||!h.to)return false;const n=new Date(),p=x=>String(x).padStart(2,"0");
 const md=p(n.getMonth()+1)+"-"+p(n.getDate()),k=h.from.length>5?n.getFullYear()+"-"+md:md;
 return h.from<=h.to?(k>=h.from&&k<=h.to):(k>=h.from||k<=h.to)}
async function applyHero(){try{const L=(CFG.hero||[]).filter(h=>h&&h.img);const fam=document.querySelector("#splash .fam");if(!fam||!L.length)return;
 const dated=L.filter(heroOn),plain=L.filter(h=>!h.from&&!h.to);
 const pool=dated.length?dated:[...(CFG.heroKeep===false&&plain.length?[]:[null]),...plain];
 const h=pool[Math.random()*pool.length|0];if(!h)return;
 const c=await dbGet("H:"+h.img).catch(()=>null);if(!c||c.v!==(h.v||1)||!c.b)return;
 document.querySelectorAll("#splash .hs").forEach(e=>e.remove());fam.style.transition="opacity .3s";fam.style.opacity=0;fam.onload=()=>{fam.style.opacity=1};fam.classList.toggle("alt",!!h.alt);fam.parentElement.classList.toggle("alt",!!h.alt);fam.src=URL.createObjectURL(c.b)}catch(e){}}
async function cacheHero(){for(const h of (CFG.hero||[])){if(!h||!h.img)continue;try{const c=await dbGet("H:"+h.img);if(c&&c.v===(h.v||1))continue;
 const r=await fetch(LV_BASE+h.img+"?v="+(h.v||1));if(!r.ok)continue;await dbPut("H:"+h.img,{v:h.v||1,b:await r.blob()})}catch(e){}}}
function applyAll(){drawSoon();applyTheme();applyCss()}
applyAll();applyPatch();applyHero();
/* ---- جلب الإعدادات الجديدة ---- */
(async()=>{try{const ctl=new AbortController();setTimeout(()=>ctl.abort(),8000);
 const r=await fetch(LV_BASE+"config.json?t="+Date.now(),{cache:"no-store",signal:ctl.signal});if(!r.ok)return;const c=await r.json();
 if(!c||!Array.isArray(c.soon))return;const patchChanged=c.patch&&(c.patch!==CFG.patch||c.patchV!==CFG.patchV);
 CFG=c;localStorage.setItem("tops_cfg",JSON.stringify(c));langSync(c);applyAll();if(patchChanged)applyPatch();maybeMsg();cacheHero()}catch(e){}})();
maybeMsg();
const _go=window.go;window.go=function(id){_go(id);if(id==="home")drawSoon()};
})();
