/* رقعة ١: إضافة صور للخزنة كانت تقفلها (فتح المعرض = خروج من التطبيق) */
(function(){
 if(!window.MAK_HTML||MAK_HTML.indexOf("__pick")>-1)return;
 var h=MAK_HTML;
 h=h.replace('if(document.hidden&&vault){','if(document.hidden&&vault&&!window.__pick){');
 h=h.replace('function pickPhoto(cb){','function pickPhoto(cb){window.__pick=1;clearTimeout(window.__pickT);window.__pickT=setTimeout(function(){window.__pick=0},120000);addEventListener("focus",function(){setTimeout(function(){window.__pick=0},2000)},{once:true});');
 h=h.replace('f.onchange=()=>{','f.onchange=()=>{setTimeout(()=>{window.__pick=0},1500);');
 window.MAK_HTML=h;
 try{makUid=null;var f=document.getElementById("makF");if(f&&f.srcdoc&&window.curScr!=="mak")f.removeAttribute("srcdoc")}catch(e){}
})();

/* رقعة ٢: إيميل التواصل الصحيح Topsworld.dev@gmail.com */
(function(){
 if(window.__mailFix||typeof openUrl!=="function")return;window.__mailFix=1;
 var o=openUrl;window.openUrl=function(u){return o(String(u).replace(/Tops\.Dev\.Apps@gmail\.com/i,"Topsworld.dev@gmail.com"))};
})();

/* رقعة ٣: بانر «عصاير تيتا» الجديد فوق الألعاب بالرئيسية (بيفتح القسم الأونلاين juice) */
(function(){
 if(window.__jzBan)return;window.__jzBan=1;
 var B=LV_BASE+"modules/juice/img/",T=window.tL||String; /* tL = ترجمة التطبيق (النسخ القديمة بلاها) */
 var st=document.createElement("style");st.id="jzBanCss";
 st.textContent='#soonBox .sc[onclick*="\'juice\'"]{display:none}'
 +'.game.jzb{min-height:122px;margin-top:26px;overflow:visible;padding:12px 16px 12px min(150px,38vw);border-width:3px;background:radial-gradient(120% 140% at 20% 30%,#8fe2ff,#2f8cf0 60%,#1f6fd1);box-shadow:0 5px 0 var(--navy),0 0 0 4px #ffd23c,0 8px 22px #1f6fd166}'
 +'.game.jzb::before{content:"";position:absolute;inset:0;border-radius:26px;background:repeating-conic-gradient(from 0deg at 22% 45%,#ffffff26 0 9deg,#ffffff00 9deg 20deg);pointer-events:none}'
 +'.game.jzb .jzl{position:absolute;left:-2px;bottom:-4px;width:min(150px,38vw);filter:drop-shadow(0 4px 4px #16204855);animation:jzbob 2.6s ease-in-out infinite}.game.jzb .jzl img{width:100%;display:block}'
 +'.game.jzb .jzl b{position:absolute;left:15%;right:15%;top:60.5%;transform:translateY(-50%);text-align:center;font-weight:900;font-size:min(16px,4.1vw);line-height:1;color:var(--navy);text-shadow:none;white-space:nowrap}'
 +'.game.jzb h3{font-size:27px}.game.jzb p{font-size:15px}'
 +'.game.jzb .jzn{position:absolute;top:-14px;right:14px;background:linear-gradient(#ff6b5a,#e0352a);color:#fff;font-weight:900;font-size:16px;border:2.5px solid var(--navy);border-radius:14px;padding:1px 12px;transform:rotate(4deg);box-shadow:0 3px 0 var(--navy);animation:jzpulse 1.4s ease-in-out infinite}'
 +'@keyframes jzbob{50%{transform:translateY(-6px) rotate(-3deg)}}@keyframes jzpulse{50%{transform:rotate(4deg) scale(1.1)}}';
 document.head.appendChild(st);
 function draw(){var g=document.querySelector("#home .games");if(!g||document.getElementById("jzBan"))return;
  var d=document.createElement("div");d.id="jzBan";d.className="game jzb";d.onclick=function(){if(window.soonTap)soonTap("juice")};
  d.innerHTML='<div class="jzl"><img src="'+B+'logo_badge.webp" alt=""><b>'+T("عصاير تيتا")+'</b></div><div style="flex:1;position:relative"><h3>'+T("عصاير تيتا")+'</h3><p>'+T("رتّب العصير بالقزايز! 🧃")+'</p></div><span class="jzn">'+T("جديد!")+'</span>';
  g.insertBefore(d,g.firstChild)}
 draw();
})();

/* رقعة ٤: «شخصيات العيلة» بخزانة الصور صارت للعيلة بس (طلعنا الجيران: أبو صالح، الجارة، الدليفري).
   اللي عم يستعمل وحدة منهن من قبل بتضل صورته متل ما هي. */
(function(){
 if(window.__avFam||typeof AVP==="undefined")return;window.__avFam=1;
 ["abu","neighbor","delivery"].forEach(function(k){var i=AVP.findIndex(function(a){return a[0]===k});if(i>=0)AVP.splice(i,1)});
})();

/* رقعة ٥: إطارات الصور الفخمة الجديدة (صورها بمجلد frames/ بالمستودع).
   نفس المفاتيح القديمة (blue silver wood stars gold crown) فاللي شاري إطار بيضل معه، وانضاف juice و tops. */
(function(){
 if(window.__frNew||typeof FRS==="undefined"||typeof pav!=="function")return;window.__frNew=1;
 var B=LV_BASE+"frames/",V="?v=1";
 FRS.length=0;
 [["blue",0,"سماوي"],["silver",100,"فضّي"],["wood",150,"خشب الياسمين"],["juice",200,"العصاير"],["stars",250,"ليالي القمر"],["gold",300,"ذهبي فاخر"],["tops",400,"المحقّق توبس"],["crown",500,"ملكي"]].forEach(function(f){FRS.push(f)});
 var st=document.createElement("style");st.id="frNewCss";
 st.textContent='.pav.nf .pin{inset:12%;border-radius:10%}.pav.nf .pfx{position:absolute;left:-24%;top:-24%;width:148%;height:148%;max-width:none;pointer-events:none;filter:drop-shadow(0 2px 2px #16204833)}'
 +'.ct .pav.nf{width:84%;margin:2px auto 12%}';
 document.head.appendChild(st);
 pav=function(av,fr){fr=fr||"blue";if(!FRS.some(function(f){return f[0]===fr}))fr="blue";
  return '<span class="pav nf"><span class="pin"><img src="p_'+av+'.webp" alt=""></span><img class="pfx" src="'+B+'fr_'+fr+'.webp'+V+'" alt=""></span>'};
 try{var p=players[cur],h=document.getElementById("hav");if(p&&h)h.innerHTML=pav(p.av,p.fr)+'<i class="paint">🎨</i>'}catch(e){}
 try{if(window.curScr==="closet")drawCloset()}catch(e){}
})();

/* رقعة ٦: قسم «من حول العالم 🌍» بمطبخ العيلة (وصفاته بـ recipes.json بـ c:"wd"، وأيقونته recipes/ki_wd.webp) */
(function(){
 if(window.__kWorld||typeof KITCHEN_CATS==="undefined")return;window.__kWorld=1;
 KITCHEN_CATS.wd=["من حول العالم","🌍"];
 if(typeof kHome==="function"){var kh=kHome;kHome=function(){var r=kh.apply(this,arguments);
  var im=document.querySelector('#kcats img[src="ki_wd.webp"]');if(im)im.src=LV_BASE+"recipes/ki_wd.webp?v=1";return r}}
 try{if(window.curScr==="kitchen")kHome()}catch(e){}
})();

/* رقعة ٧: زر مستطيل «✍️ بطاقاتي» جنب زر الرسالة 📩 بالرئيسية (بيفتح القسم الأونلاين cards) */
(function(){
 if(window.__cdBtn)return;window.__cdBtn=1;
 var st=document.createElement("style");st.id="cdBtnCss";
 st.textContent='#soonBox .sc[onclick*="\'cards\'"]{display:none}'
 +'#home .mailb.cdr{left:52px;width:auto;padding:0 12px 0 10px;display:flex;align-items:center;gap:5px;font:inherit;font-weight:900;font-size:16px;color:var(--navy);white-space:nowrap;overflow:visible}'
 +'.cdr b{display:inline-block;font-size:20px;line-height:1;animation:cdw 3.2s ease-in-out infinite;transform-origin:70% 80%}'
 +'@keyframes cdw{0%,70%,100%{transform:rotate(0)}78%{transform:rotate(-16deg)}86%{transform:rotate(10deg)}93%{transform:rotate(-4deg)}}'
 +'.cdr i{position:absolute;top:-10px;right:-10px;background:linear-gradient(#ff6b5a,#e0352a);color:#fff;font-style:normal;font-weight:900;font-size:10px;line-height:1;border:1.5px solid var(--navy);border-radius:8px;padding:2px 4px;transform:rotate(8deg)}';
 document.head.appendChild(st);
 function add(){var g=document.querySelector("#home .greet");if(!g||g.querySelector(".cdr"))return;if(window.LANG&&LANG!=="ar"&&!(window.TOPS&&TOPS.has&&TOPS.has("cards")))return;
  var b=document.createElement("button");b.className="mailb cdr";b.setAttribute("aria-label",(window.tL||String)("بطاقاتي"));
  var seen=false;try{seen=!!localStorage.getItem("tops_cd_seen")}catch(e){}
  b.innerHTML='<b>✍️</b>'+(window.tL||String)("بطاقاتي")+(seen?'':'<i>'+(window.tL||String)("جديد")+'</i>');
  b.onclick=function(){if(typeof soonTap==="function")soonTap("cards")};g.appendChild(b)}
 add();setTimeout(add,1500);setTimeout(add,6000);
})();

/* رقعة ٨: بانر «قضايا عيلتنا 🕵️» (تجريبي) تحت بانر عصاير تيتا بالرئيسية (بيفتح القسم الأونلاين cases) */
(function(){
 if(window.__csBan)return;window.__csBan=1;
 var B=LV_BASE+"modules/cases/img/";
 var st=document.createElement("style");st.id="csBanCss";
 st.textContent='#soonBox .sc[onclick*="\'cases\'"]{display:none}'
 +'.game.csb{min-height:112px;margin-top:22px;overflow:visible;padding:12px 16px 12px min(130px,34vw);border-width:3px;background:radial-gradient(120% 140% at 20% 30%,#c9a8ff,#7b4fe0 60%,#5b33c4);box-shadow:0 5px 0 var(--navy),0 8px 22px #5b33c466}'
 +'.game.csb .csl{position:absolute;left:10px;bottom:8px;width:min(104px,28vw);aspect-ratio:1;animation:csbob 2.8s ease-in-out infinite}'
 +'.game.csb .csl img{width:100%;height:100%;border-radius:50%;border:3px solid var(--navy);background:#fff;display:block;box-shadow:0 4px 0 #16204866}'
 +'.game.csb .csl b{position:absolute;right:-12px;bottom:-6px;font-size:40px;line-height:1;transform:rotate(-12deg);filter:drop-shadow(0 2px 2px #0005)}'
 +'.game.csb h3{font-size:25px;color:#fff}.game.csb p{font-size:14.5px;color:#f1e9ff}'
 +'.game.csb .csn{position:absolute;top:-14px;right:14px;background:linear-gradient(#ffe066,#ffb51f);color:var(--navy);font-weight:900;font-size:14px;border:2.5px solid var(--navy);border-radius:14px;padding:1px 10px;transform:rotate(4deg);box-shadow:0 3px 0 var(--navy)}'
 +'@keyframes csbob{50%{transform:translateY(-5px) rotate(3deg)}}';
 document.head.appendChild(st);
 /* بالإنجليزي والألماني يطلع بس لما تنزل ترجمته ("en"/"de" بـ config.json) */
 function ok(id){return !window.LANG||LANG==="ar"||!!(window.TOPS&&TOPS.has&&TOPS.has(id))}
 function draw(){var g=document.querySelector("#home .games");if(!g||document.getElementById("csBan")||!ok("cases"))return;
  var d=document.createElement("div");d.id="csBan";d.className="game csb";d.onclick=function(){if(window.soonTap)soonTap("cases")};
  d.innerHTML='<div class="csl"><img src="'+B+'av_tops.webp" alt=""><b>🔍</b></div><div style="flex:1;position:relative"><h3>'+(window.tL||String)("قضايا عيلتنا")+'</h3><p>'+(window.tL||String)("مين أكل الكنافة؟ اكتشف الفاعل! 🕵️")+'</p></div><span class="csn">'+(window.tL||String)("🧪 تجريبي")+'</span>';
  var j=g.querySelector(".g4.hero")||document.getElementById("jzBan"); /* القضايا تحت «ألغاز عيلتنا» */
  if(j&&j.nextSibling)g.insertBefore(d,j.nextSibling);else g.appendChild(d)}
 draw();setTimeout(draw,1500);setTimeout(draw,6000);
})();

/* رقعة ٩: نزّلنا الأيقونات والمحتوى شوي من فوق لأن الكاميرا كانت فوقها (الخلفية بتضل متل ما هي لفوق)،
   وخطوط النصوص صارت أنعم بستروك خفيف كتير من برّا الحرف بس.
   عصاير تيتا وقضايا عيلتنا بينزلوا من جوّا لعبتهم (--sa بـ juice.js و .inapp بـ cases.js) */
(function(){
 var old=document.getElementById("safeTopCss");if(old)old.remove();
 try{var vp=document.getElementById("vp");if(vp&&vp.content.indexOf("viewport-fit")<0)vp.content+=",viewport-fit=cover"}catch(e){}
 var st=document.createElement("style");st.id="safeTopCss";
 st.textContent=':root{--st:max(env(safe-area-inset-top,0px),32px)}'
 +'.screen{padding-top:var(--st)!important}'
 +'.screen .top{top:calc(-1 * var(--st))!important;margin-top:calc(-1 * var(--st))!important;padding-top:calc(10px + var(--st))!important}'
 +'.screen .ghead{top:calc(-1 * var(--st))!important;margin-top:calc(2px - var(--st))!important;padding-top:calc(10px + var(--st))!important}'
 +'.back{top:calc(12px + var(--st))!important}'
 +'#app h1,#app h2,#app h3,#app h4,#app p,#app .chip,#app small,#app span,#app b,#app label,#app li,#xmod .big{-webkit-text-stroke:.25px currentColor;paint-order:stroke fill}';
 document.head.appendChild(st);
})();

/* رقعة ١٠: رابط المشاركة صار قصير topstobe.com/app (صفحة الموقع وفيها زر التحميل من Google Play)
   بكل رسائل «شارك» وكرت الوصفة. زر «قيّمنا» بيضل يفتح Google Play مباشرة. */
(function(){
 if(window.__shortLink)return;window.__shortLink=1;
 var L="https://play.google.com/store/apps/details?id=com.niotron.art7modern.tops",S="https://topstobe.com/app";
 var LE=encodeURIComponent(L),SE=encodeURIComponent(S);
 function fix(x){return String(x).split(LE).join(SE).split(L).join(S)}
 if(typeof shareText==="function"){var st=shareText;window.shareText=function(){var r=st.apply(this,arguments);try{shTxt=fix(shTxt)}catch(e){}return r}}
 if(typeof shareGo==="function"){var sg=shareGo;window.shareGo=function(u){return sg(fix(u))}}
 if(typeof aiSend==="function"){var as=aiSend;window.aiSend=function(m){m=String(m);if(/^share/.test(m))m=fix(m);return as(m)}}
})();

/* رقعة ١١: تنبيه «في تحديث جديد» للي عنده نسخة أقدم من آخر نسخة على Google Play
   LAST = رقم آخر نسخة منشورة (كبّره بعد كل نشر فقط). النسخ ≥8 بتعرّف حالها بـ window.APPV، و7 بنعرفها من tL */
(function(){
 if(window.__upd)return;window.__upd=1;
 var LAST=7,V=window.APPV||(typeof tL==="function"?7:4);
 if(V>=LAST||typeof inApp!=="function"||!inApp()||typeof modal!=="function")return;
 var X={ar:["تحديث جديد وصل!","نسخة جديدة من ألغاز توبس صارت جاهزة، فيها لغات جديدة وتحسينات. نقاطك وعملاتك تبقى محفوظة.","⬆️ حدّث الآن","لاحقًا","تحديث"],
  en:["New update!","A new version of Tops Quiz is ready. Your points and coins stay safe.","⬆️ Update now","Later","Update"],
  de:["Neues Update!","Eine neue Version von Tops Quiz ist da. Deine Punkte und Münzen bleiben erhalten.","⬆️ Jetzt aktualisieren","Später","Update"]};
 var t=X[window.LANG||"ar"]||X.en,st=document.createElement("style");
 st.textContent="#updB{position:relative;width:100%;display:flex;align-items:center;gap:10px;background:linear-gradient(135deg,#ffd54a,#ff9f1c);border:2.5px solid var(--navy);border-radius:20px;padding:9px 14px;margin:4px 0 10px;box-shadow:0 4px 0 var(--navy);font-family:inherit;font-weight:900;font-size:18px;color:var(--navy);cursor:pointer}#updB i{font-style:normal;font-size:26px}#updB u{text-decoration:none;margin-inline-start:auto;background:var(--navy);color:#fff;border-radius:14px;padding:4px 12px;font-size:15px}";
 document.head.appendChild(st);
 window.__updGo=function(){closeM();openUrl(STORE)};
 function bar(){var g=document.querySelector("#home .games");if(!g||document.getElementById("updB"))return;var b=document.createElement("button");b.id="updB";b.innerHTML="<i>🎉</i>"+t[0]+"<u>"+t[4]+"</u>";b.onclick=window.__updGo;g.parentNode.insertBefore(b,g)}
 function ask(){try{var d=Math.floor(Date.now()/864e5),l=+localStorage.getItem("tops_updDay")||0;
  var m=document.getElementById("modal");if(d-l<2||window.curScr!=="home"||!m||m.classList.contains("on"))return;
  localStorage.setItem("tops_updDay",d);
  modal('<div style="font-size:60px;line-height:1.1">🎉</div><h2>'+t[0]+'</h2><p>'+t[1]+'</p><button class="btn green" style="width:100%" onclick="__updGo()">'+t[2]+'</button><button class="btn white" style="width:100%;margin-top:8px" onclick="closeM()">'+t[3]+'</button>')}catch(e){}}
 bar();setInterval(function(){bar();ask()},5000);
})();

/* رقعة ١٢: بانر «سرّ الصندوق 📦» أول شي بالرئيسية (بيفتح القسم الأونلاين box) */
(function(){
 return; /* مخفي مؤقتًا بطلب أحمد (24 ديسمبر 2026). للرجوع: شيل هالسطر، وbox بـ config.json يصير state open، وكبّر patchV */
 if(window.__bxBan)return;window.__bxBan=1;
 var st=document.createElement("style"),T=window.tL||String;
 st.textContent='#soonBox .sc[onclick*="\'box\'"]{display:none}'
 +'.game.bxb{min-height:150px;margin-top:20px;overflow:visible;padding:14px 16px;border-width:3px;align-items:flex-end;background:linear-gradient(90deg,#05081700 30%,#050817d9 70%),url('+LV_BASE+'modules/box/img/door.webp?v=1) 50% 84%/cover;box-shadow:0 5px 0 var(--navy),0 8px 22px #0b123066}'
 +'.game.bxb h3{font-size:27px;color:#ffd45e;text-shadow:0 2px 6px #000}.game.bxb p{font-size:15px;color:#fff;text-shadow:0 1px 4px #000}'
 +'.game.bxb .bxn{position:absolute;top:-14px;right:14px;background:linear-gradient(#ff7a6b,#d8394b);color:#fff;font-weight:900;font-size:14px;border:2.5px solid var(--navy);border-radius:14px;padding:1px 10px;transform:rotate(3deg);box-shadow:0 3px 0 var(--navy)}';
 document.head.appendChild(st);
 function ok(){return !window.LANG||LANG==="ar"||!!(window.TOPS&&TOPS.has&&TOPS.has("box"))}
 function draw(){var g=document.querySelector("#home .games"),d=document.getElementById("bxBan");if(!g||!ok())return;
  if(!d){d=document.createElement("div");d.id="bxBan";d.className="game bxb";d.onclick=function(){if(window.soonTap)soonTap("box")};
   d.innerHTML='<div style="flex:1;position:relative;text-align:start;padding-inline-end:38%"><h3>'+T("سرّ الصندوق")+'</h3><p>'+T("من طرق الباب ليلًا؟ 👀")+'</p></div><span class="bxn">'+T("🔥 الحلقة 2 نزلت")+'</span>'}
  if(g.firstChild!==d)g.insertBefore(d,g.firstChild)}
 draw();setTimeout(draw,1700);setTimeout(draw,6200);
})();
