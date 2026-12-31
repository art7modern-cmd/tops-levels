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

/* رقعة ١٣: ترتيب الرئيسية: زر أكمل اللعب، المميّزة، العصاير، ألعاب المعلومات بشبكة، الدوري، المطبخ والأدوات، ثم قريبًا */
(function(){
 if(window.__home2)return;window.__home2=1;
 var L=window.LANG||"ar",I=L==="ar"?0:L==="de"?2:1,T=window.tL||String,B=LV_BASE+"modules/home/";
 var X={go:["أكمل اللعب","Keep playing","Weiterspielen"],st:["ابدأ اللعب","Start playing","Jetzt spielen"],q:["ألعاب المعلومات","Quiz games","Quizspiele"],t:["للعيلة والبيت","For home & family","Für Zuhause & Familie"],
  money:["مصروف البيت","Budget","Haushalt"],mak:["مكتبتي","My library","Bibliothek"],kids:["ركن الصغار","Kids corner","Kinderecke"],cards:["بطاقاتي","My cards","Karten"],
  by:["بيتي","My Home","Mein Zuhause"],by0:["ازرع وردة في حديقتك 🌷","Grow a flower in your garden 🌷","Pflanze eine Blume 🌷"],by1:["زرعتك عطشى! 💧","Your plant is thirsty! 💧","Deine Pflanze hat Durst! 💧"],by2:["وردتك تفتّحت! 🌸","Your flower bloomed! 🌸","Deine Blume blüht! 🌸"]};
 function x(k){return X[k][I]}
 var IC={};"g1 g2 g3 gar kids cards money mak ramadan msg".split(" ").forEach(function(k){IC[k]=B+k+".webp?v=1"});
 function ic(k,e){return '<img src="'+IC[k]+'" alt="" data-e="'+(e.length<9?e:"")+'" onerror="this.replaceWith(this.dataset.e)">'}
 var st=document.createElement("style");
 st.textContent='#home .mailb.moneyb,#home .mailb.makb,#home .mailb.cdr{display:none!important}'
 +'#home .greet{min-height:0;padding-top:0!important;margin-top:4px}#home .greet img{height:96px}#home .greet .mailb{top:4px}'
 +'#home .game.gar{background:linear-gradient(135deg,#ff8fc0,#e0468c)}'
 +'#hGo{width:94%;display:flex;align-items:center;gap:10px;margin:12px 0 2px;padding:5px 12px;border:3px solid var(--navy);border-radius:26px;background:linear-gradient(#ffe66e,#ffd23c 50%,#ffb81c);box-shadow:0 5px 0 var(--navy),inset 0 3px 0 #ffffff99;color:var(--navy);font:inherit;cursor:pointer;text-align:start}'
 +'#hGo:active{transform:translateY(3px);box-shadow:0 2px 0 var(--navy)}#hGo img{width:40px;flex:none;animation:bob 1.6s ease-in-out infinite}[dir=ltr] #hGo img{scale:-1 1}'
 +'#hGo>div{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}#hGo b{font-weight:900;font-size:20px;line-height:1.3}#hGo span{font-weight:700;font-size:15px;line-height:1.3;opacity:.85}'
 +'.hsec{width:94%;margin:20px 0 9px;text-align:start}'
 +'.hgrid{display:grid;grid-template-columns:1fr 1fr;gap:13px}'
 +'.hgrid .game{flex-direction:column;gap:6px;padding:12px 10px 13px;text-align:center;border-radius:26px}.hgrid .game>div:last-child{width:100%;flex:none!important}'
 +'.hgrid .game h3{font-size:min(21px,5.2vw);white-space:nowrap}.hgrid .game p{display:none}.hgrid .game .bar{margin:7px 8px 0}'
 +'.hgrid .ic{width:104px;height:104px;font-size:60px;background:radial-gradient(#ffffff59,#fff0 68%);border:0}.hgrid .ic img,.htools i img,.sc.lk img.hr{display:block;filter:drop-shadow(0 3px 0 #16204838)}.hgrid .ic img{width:100%}'
 +'#home .mailb img.hm{width:34px;height:34px;display:block}#soonBox .sc img.hr{height:84px;margin:0 auto}'
 +'.htools{width:94%;display:grid;grid-template-columns:repeat(4,1fr);gap:9px}'
 +'.htools button{position:relative;border:2.5px solid var(--navy);border-radius:20px;background:#fff;box-shadow:0 4px 0 var(--navy);padding:8px 2px 7px;font:inherit;font-weight:900;font-size:min(13.5px,3.4vw);line-height:1.2;color:var(--navy);cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:3px}'
 +'.htools button:active{transform:translateY(3px);box-shadow:0 1px 0 var(--navy)}.htools i{font-style:normal;height:54px;font-size:40px;line-height:54px}.htools i img{height:54px}'
 +'#hBy{position:relative;width:94%;height:150px;margin:6px 0 13px;padding:0;border:3px solid var(--navy);border-radius:26px;overflow:hidden;box-shadow:0 5px 0 var(--navy);cursor:pointer;font:inherit;background:#8cc936}#hBy:active{transform:translateY(3px);box-shadow:0 2px 0 var(--navy)}#hBy img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 42%}'
 +'#hBy span{position:absolute;left:0;right:0;bottom:0;display:flex;align-items:center;gap:10px;padding:5px 14px;background:#fffdf4;border-top:3px solid var(--navy);color:var(--navy);text-align:start}#hBy b{font-weight:900;font-size:21px;line-height:1.4}#hBy small{font-weight:700;font-size:15px}#hBy.al span{background:#ffe27a}#hBy i{display:none;position:absolute;top:9px;inset-inline-end:10px;width:20px;height:20px;border-radius:50%;background:#ff4b3e;border:3px solid #fff;animation:jzpulse 1.2s infinite}#hBy.al i{display:block}'
 +'#home .momk{margin:0 0 2px}#home .card.lg{margin-top:20px}'
 +'#soonBox .sc.op,#soonBox .sc[onclick*="\'liar\'"],#soonBox .sc[onclick*="\'online\'"]{display:none!important}#soonBox .sgrid{grid-template-columns:1fr}'
 +'#home .game.csb{margin-top:26px}';
 document.head.appendChild(st);
 var N={g1:"خمّن البلد",g2:"سؤال وجواب",g3:"خمّن الإيموجي",g4:"ألغاز عيلتنا",arcade:"ألعاب سريعة",juice:"عصاير تيتا",cases:"قضايا عيلتنا"};
 function P(){try{return players[cur]}catch(e){}}
 function note(id){var p=P();if(p&&N[id]){p.lastG=id;try{persist()}catch(e){}}}
 var g0=window.go;window.go=function(id){note(id);var r=g0.apply(this,arguments);if(id==="home"){lay();setTimeout(lay,60)}return r};
 var s0=window.soonTap;if(s0)window.soonTap=function(id){note(id);return s0.apply(this,arguments)};
 function open(id){if(id==="juice"||id==="cases")soonTap(id);else{tap();go(id)}}
 function upd(){var b=document.getElementById("hGo"),p=P();if(!b||!p)return;var l=p.lastG&&N[p.lastG]?p.lastG:"";
  b.style.display=l?"":"none"; /* لاعب جديد: الزر مخفي لحد ما يلعب أول لعبة */
  b.querySelector("b").textContent=x(l?"go":"st");b.querySelector("span").textContent=T(N[l||"g4"])}
 function has(id){return !!document.querySelector('#soonBox .sc.op[onclick*="\''+id+'\'"]')}
 function sec(t){var d=document.createElement("div");d.className="sec-t hsec";d.textContent=t;return d}
 function tools(){var d=document.getElementById("hTools");if(!d)return;var h="";
  if(has("kids"))h+='<button onclick="soonTap(\'kids\')"><i>'+ic("kids","🕌")+'</i>'+x("kids")+'</button>';
  if(document.querySelector("#home .cdr"))h+='<button onclick="soonTap(\'cards\')"><i>'+ic("cards","✍️")+'</i>'+x("cards")+'</button>';
  if(window.moneyOpen)h+='<button onclick="moneyOpen()"><i>'+ic("money","💰")+'</i>'+x("money")+'</button>';
  if(window.openMak&&!has("bayti"))h+='<button onclick="tap();openMak()"><i>'+ic("mak","🔑")+'</i>'+x("mak")+'</button>';
  if(d.__h!==h){d.__h=h;d.innerHTML=h;d.style.gridTemplateColumns="repeat("+d.children.length+",1fr)"}
  /* بانر «بيتي» العريض: بيبيّن إذا في زرعة عطشى أو وردة جاهزة */
  var bn=document.getElementById("hBy");if(has("bayti")){if(!bn){bn=document.createElement("button");bn.id="hBy";bn.innerHTML='<img src="'+LV_BASE+'modules/bayti/banner.webp?v=1" alt=""><span><b></b><small></small></span><i></i>';bn.onclick=function(){soonTap("bayti")};d.parentNode.insertBefore(bn,d)}
   var c=byN();bn.querySelector("b").textContent=x("by");bn.querySelector("small").textContent=x("by"+c);bn.classList.toggle("al",c>0)}
  var s=document.getElementById("soonBox");if(s)s.style.display=has2()?"":"none"}
 function byN(){var p=P(),l=p&&p.by&&p.by.p||[],n=Date.now(),r=0;l.forEach(function(a){if(!a)return;var e=a.s&&n-a.t>=a.d;if(e&&a.s>=3)r=2;else if((!a.s||e)&&r<2)r=1});return r}
 function has2(){return [].some.call(document.querySelectorAll("#soonBox .sc"),function(e){return getComputedStyle(e).display!=="none"})}
 function lay(){var h=document.getElementById("home"),g=h&&h.querySelector(".games");if(!g)return;
  var gr=h.querySelector(".greet"),hero=g.querySelector(".g4"),lg=h.querySelector(".card.lg"),mk=h.querySelector(".momk"),so=document.getElementById("soonBox"),jz=document.getElementById("jzBan"),cs=document.getElementById("csBan");
  if(!document.getElementById("hGo")){
   var b=document.createElement("button");b.id="hGo";b.innerHTML='<img src="b_play.webp" alt=""><div><b></b><span></span></div>';b.onclick=function(){var p=P();open(p&&p.lastG&&N[p.lastG]?p.lastG:"g4")};
   gr.parentNode.insertBefore(b,g);
   var q=document.createElement("div");q.className="hgrid";q.id="hGrid";["g1","g2","g3","gar"].forEach(function(k){var e=g.querySelector(".game."+k);if(e){q.appendChild(e);e.querySelector(".ic").innerHTML=ic(k,e.querySelector(".ic").textContent)}});
   var s=sec(x("q"));s.style.width="100%";s.style.margin="8px 0 -4px";g.appendChild(s);g.appendChild(q);
   var a=so||g.nextSibling,pa=g.parentNode,t=document.createElement("div");t.className="htools";t.id="hTools";
   if(lg)pa.insertBefore(lg,a);pa.insertBefore(sec(x("t")),a);if(mk)pa.insertBefore(mk,a);pa.insertBefore(t,a);
   }
  if(hero&&g.firstElementChild!==hero&&!(document.getElementById("updB")===g.firstElementChild))g.insertBefore(hero,g.firstChild);
  if(jz&&hero.nextElementSibling!==jz)g.insertBefore(jz,hero.nextSibling);
  if(cs&&g.lastElementChild!==cs)g.appendChild(cs);
  if(I===0){var f=function(e,t){e=e&&e.querySelector("p");if(e&&e.textContent!==t)e.textContent=t};f(jz,"رتّب كل لون في قارورة! 🧃");f(cs,"من أكل الكنافة؟ اكتشف الفاعل! 🕵️")}
  var m=gr.querySelector(".mailb:not(.moneyb):not(.makb):not(.cdr)");if(m&&!m.querySelector("img")){m.innerHTML=ic("msg","📩");m.firstChild.className="hm"}
  var ra=document.querySelector('#soonBox .sc[onclick*="\'ramadan\'"]');if(ra&&!ra.querySelector("img.hr")){var w=document.createTreeWalker(ra,4),n;while(n=w.nextNode())if(n.nodeValue.trim()==="🌙"){var z=document.createElement("span");z.innerHTML=ic("ramadan","🌙");z.firstChild.className="hr";n.replaceWith(z.firstChild);break}}
  tools();upd()}
 lay();[400,1600,3500,6100].forEach(function(t){setTimeout(lay,t)});
})();

/* رقعة ١٤: «ألغاز عيلتنا» بتفتح طريق المراحل (القسم الأونلاين road). إذا ما قدر يحمّله بترجع اللستة القديمة */
(function(){
 if(window.__road)return;window.__road=1;
 var g=window.go;
 window.go=function(id){var me=this,a=arguments;
  if(id==="g4"&&typeof soonTap==="function"&&document.querySelector('#soonBox .sc.op[onclick*="\'road\'"]')){
   try{players[cur].lastG="g4";persist()}catch(e){}
   return Promise.resolve(soonTap("road")).then(function(){if(!document.getElementById("rdWrap"))g.call(me,"g4")})}
  return g.apply(this,a)};
})();

/* رقعة ١٥: كرت «فُكّها! 🔩» العريض أول الألعاب السريعة (بيفتح القسم الأونلاين fokha) */
(function(){
 if(window.__fkCard)return;window.__fkCard=1;
 var st=document.createElement("style");st.id="fkCardCss";
 st.textContent='#soonBox .sc[onclick*="\'fokha\'"]{display:none!important}'
 +'#agrid .agc.fkc{grid-column:1/-1;flex-direction:row;gap:14px;text-align:start;padding:16px 16px 12px;margin-top:10px;background:linear-gradient(135deg,#ffb3c4,#e8557f)}'
 +'.agc.fkc svg{width:92px;height:92px;flex:none;display:block}.agc.fkc>div{flex:1}.agc.fkc b{display:block;font-size:25px;line-height:1.3}.agc.fkc small{display:block;font-size:15px}'
 +'.agc.fkc .fkn{position:absolute;top:10px;inset-inline-end:14px;margin:0;background:linear-gradient(#ff6b5a,#e0352a);color:#fff;font-size:15px;border:2.5px solid var(--navy);border-radius:14px;padding:0 11px;transform:rotate(4deg);box-shadow:0 3px 0 var(--navy)}';
 document.head.appendChild(st);
 function sc(x,y,c,d,k){return '<circle cx="'+x+'" cy="'+(y+2)+'" r="11" fill="'+d+'"/><circle cx="'+x+'" cy="'+y+'" r="11" fill="'+c+'"/><path d="M'+(x-6)+' '+y+'h12M'+x+' '+(y-6)+'v12" stroke="'+k+'" stroke-width="4.5" stroke-linecap="round"/>'}
 var ART='<svg viewBox="0 0 100 100" aria-hidden="true"><path d="M20 42L22 10L46 24M80 42L78 10L54 24" fill="#ff9f70" stroke="#fff" stroke-width="4" stroke-linejoin="round"/><ellipse cx="50" cy="55" rx="42" ry="36" fill="#ffd7a3" stroke="#fff" stroke-width="4"/><path d="M29 50q5-7 10 0M61 50q5-7 10 0M44 64q6 7 12 0" fill="none" stroke="#5a2f1c" stroke-width="3.5" stroke-linecap="round"/>'+sc(50,32,"#ad5cff","#7a2fd0","#4d1795")+sc(22,66,"#ff4156","#c91f38","#8f0f26")+sc(78,66,"#17d873","#0a9e4e","#046332")+'</svg>';
 function add(){var g=document.getElementById("agrid");if(!g||!g.children.length||document.getElementById("fkCard"))return;
  if(window.LANG&&LANG!=="ar"&&!(window.TOPS&&TOPS.has&&TOPS.has("fokha")))return;
  if(!document.querySelector('#soonBox .sc.op[onclick*="\'fokha\'"]'))return;
  var p={};try{p=players[cur].fk||{}}catch(e){}
  var d=document.createElement("div");d.id="fkCard";d.className="agc fkc";d.onclick=function(){soonTap("fokha")};
  var x={ar:["فُكّها!","فك البراغي واكتشف المفاجأة","جديد!"],de:["Schraub los!","Löse die Schrauben und finde die Überraschung","Neu!"]}[window.LANG||"ar"]||["Unscrew It!","Undo the screws and find the surprise","New!"];
  d.innerHTML=ART+'<div><b>'+x[0]+'</b><small>'+x[1]+'</small>'+(p.mx?'<i dir="ltr">'+Math.min(20,p.mx)+' / 20</i>':'')+'</div><i class="fkn">'+x[2]+'</i>';
  g.insertBefore(d,g.firstChild)}
 var g0=window.go;window.go=function(id){var r=g0.apply(this,arguments);if(id==="arcade")add();return r};
 if(window.curScr==="arcade")add();
})();

/* رقعة ١٦: أسئلة ومراحل إضافية لألعاب المعلومات (modules/more.js، المصدر source/questions). لتحديثها: كبّر V */
(function(){
 if(window.__moreL||(window.LANG&&LANG!=="ar"))return;window.__moreL=1;
 var V=1,K="M:modules/more.js";
 (async function(){var o=null,js;try{o=await dbGet(K)}catch(e){}
  if(o&&o.v===V)js=o.js;
  else try{var r=await fetch(LV_BASE+"modules/more.js?v="+V,{cache:"no-store"});if(!r.ok)throw 0;js=await r.text();try{await dbPut(K,{v:V,js:js})}catch(e){}}catch(e){js=o&&o.js}
  if(js)try{new Function(js)()}catch(e){console.warn("more",e)}})();
})();

/* رقعة ١٧: شكل جديد لخانات ألعاب المعلومات (المصدر source/quiz-look) */
(function(){
 if(window.__qLook)return;window.__qLook=1;
 var G4=[["#5cc4ff","#1f7fe8"],["#b18cff","#7440e0"],["#ffc04d","#f5821f"],["#ff92bd","#e8478a"],["#4fdcc6","#109c92"],["#8fa2ff","#4357d6"],["#ffa184","#e65a3c"],["#8ddc5c","#3f9f34"]];
 var gl="inset 0 3px 0 #ffffff80,inset 0 -5px 0 #00000026",ink="text-shadow:0 2px 0 #16204899,0 0 3px #16204866;color:#fff",s="";
 G4.forEach(function(c,i){var g="background:linear-gradient("+c[0]+","+c[1]+")";
  s+="#g1list .stg:nth-child(8n+"+(i+1)+"),#g3list .stg:nth-child(8n+"+(i+1)+"),#g2cats .cat:nth-child(8n+"+(i+1)+"){"+g+"}"});
 [[0,"أ","A"],[1,"ب","B"],[2,"ج","C"],[3,"د","D"]].forEach(function(a){var c=G4[a[0]],n="#g1o:not(.tf) .opt:nth-child("+(a[0]+1)+")";
  s+=n+"{background:linear-gradient("+c[0]+","+c[1]+")}#g1o:not(.tf):not(.flags) .opt:nth-child("+(a[0]+1)+")::before{content:'"+a[1]+"';color:"+c[1]+"}[dir=ltr] #g1o:not(.tf):not(.flags) .opt:nth-child("+(a[0]+1)+")::before{content:'"+a[2]+"'}"});
 var L=":is(#g1list,#g3list) .stg";
 s+=L+"{border-width:3px;border-radius:28px;min-height:96px;padding:9px 12px;gap:13px;margin-bottom:14px;overflow:hidden;box-shadow:0 6px 0 var(--navy),"+gl+"}"
 +L+":active{transform:translateY(4px);box-shadow:0 2px 0 var(--navy),"+gl+"}"
 +L+"::after{content:'';position:absolute;width:150px;height:150px;border-radius:50%;background:#ffffff1f;inset-inline-end:-46px;top:-62px;pointer-events:none}"
 +L+" .si{width:70px;height:70px;flex:none;display:flex;align-items:center;justify-content:center;font-size:42px;line-height:1;border-radius:22px;background:linear-gradient(#fff,#e8f0ff);border:2.5px solid var(--navy);box-shadow:inset 0 -5px 0 #16204817}"
 +L+" .sn{position:absolute;z-index:1;top:3px;inset-inline-start:4px;width:30px;height:30px;font-size:17px;box-shadow:0 2px 0 var(--navy)}"
 +L+" b{font-size:22px;line-height:1.35;"+ink+"}"+L+" small{font-size:15px;color:#fff;text-shadow:0 1px 2px #162048aa}"
 +L+" .ss,#g2cats .cat small{display:flex;gap:1px;letter-spacing:0;position:relative;z-index:1;background:#16204847;border-radius:14px;padding:4px 7px;align-items:center}"
 +L+" .ss img{width:22px;display:block}"+L+".lock>*:not(.knew){filter:none;opacity:1}"+L+".lock{filter:saturate(.45) brightness(.86)}"+L+".lock .ss{font-size:22px}"
 +"#g2cats .cat{border-width:3px;border-radius:26px;padding:12px 8px 12px;display:flex;flex-direction:column;align-items:center;gap:5px;box-shadow:0 6px 0 var(--navy),"+gl+"}"
 +"#g2cats .cat:active{transform:translateY(4px);box-shadow:0 2px 0 var(--navy),"+gl+"}"
 +"#g2cats .cat span{width:74px;height:74px;display:flex;align-items:center;justify-content:center;font-size:44px;line-height:1;border-radius:24px;background:linear-gradient(#fff,#e8f0ff);border:2.5px solid var(--navy);box-shadow:inset 0 -5px 0 #16204817}"
 +"#g2cats .cat b{font-size:20px;"+ink+"}#g2cats .cat small img{width:20px;display:block}"
 +"#g2cats{gap:15px 12px}#g1o{gap:14px 12px}#g1o.flags .opt{padding:12px 4px 6px;min-height:92px}#g2path .node{width:78px;height:78px;border-width:3px;box-shadow:0 6px 0 var(--navy),"+gl+"}#g2path .node b{"+ink+"}#g2path .node small{display:flex;letter-spacing:0}#g2path .node small img{width:17px}"
 +"#g2path .node.now{background:linear-gradient(#ffe66e,#ffb01c)}#g2path .node.lock{background:linear-gradient(#dde2f2,#aab3d0)}"
 +"#g1o .opt{position:relative;border-width:3px;border-radius:22px;min-height:70px;"+ink+";box-shadow:0 6px 0 var(--navy),"+gl+"}#g1o .opt:active{transform:translateY(4px);box-shadow:0 2px 0 var(--navy),"+gl+"}"
 +"#g1o:not(.tf):not(.flags) .opt{display:flex;align-items:center;justify-content:center;gap:8px;padding:8px 9px;line-height:1.3}"
 +"#g1o:not(.tf):not(.flags) .opt::before{flex:none;width:30px;height:30px;line-height:30px;border-radius:50%;background:#fff;text-shadow:none;font-size:18px;text-align:center;margin-inline-end:auto}#g1o:not(.tf):not(.flags) .opt::after{content:'';margin-inline-start:auto}"
 +"#g1o.tf .opt[data-v='صح']{background:linear-gradient(#7fe08c,#28a84f)}#g1o.tf .opt[data-v='خطأ']{background:linear-gradient(#ff9488,#de3f33)}"
 +"#g1o .opt.ok:nth-child(n){background:linear-gradient(#7fe08c,#28a84f)}#g1o .opt.no:nth-child(n){background:linear-gradient(#ff9488,#de3f33);opacity:1!important}"
 +"#play .tile{border-width:3px;border-radius:16px;height:54px;background:linear-gradient(#ffe66e,#ffb924);box-shadow:0 5px 0 var(--navy),"+gl+"}#play .slot{border-width:3px;border-radius:14px}"
 +"#play .hb{border-width:3px;box-shadow:0 5px 0 var(--navy),inset 0 -4px 0 #16204814}#hCut{background:linear-gradient(#fff,#ffd6e6)}#hSkip{background:linear-gradient(#fff,#d3e8ff)}#hTime{background:linear-gradient(#fff,#ffeab0)}"
 +"#play .qcard{border-width:3px;box-shadow:0 6px 0 var(--navy),inset 0 -6px 0 #16204810;background:linear-gradient(#fff,#f1f6ff)}";
 var st=document.createElement("style");st.id="qLookCss";st.textContent=s;document.head.appendChild(st);
 /* النجوم صور بدل الرموز */
 function deco(){document.querySelectorAll("#g1list .ss,#g3list .ss,#g2cats .cat small,#g2path .node small").forEach(function(e){var t=e.textContent;if(!/[⭐☆]/.test(t))return;
  e.innerHTML=Array.from(t).filter(function(c){return c==="⭐"||c==="☆"}).map(function(c){return '<img src="star_'+(c==="⭐"?"on":"off")+'.webp" alt="">'}).join("")})}
 var g=window.go;window.go=function(id){var r=g.apply(this,arguments);if(/^g[123]$/.test(id))deco();return r};deco();
})();

/* رقعة ١٨: البالونات وصيد الجواب بالرسم الجديد (modules/arcade.js = source/arcade/balloon.js + math.js). لتحديثها: كبّر V و patchV */
(function(){
 if(window.__arcL)return;window.__arcL=1;
 var V=1,K="M:modules/arcade.js";
 (async function(){var o=null,js;try{o=await dbGet(K)}catch(e){}
  if(o&&o.v===V)js=o.js;
  else try{var r=await fetch(LV_BASE+"modules/arcade.js?v="+V,{cache:"no-store"});if(!r.ok)throw 0;js=await r.text();try{await dbPut(K,{v:V,js:js})}catch(e){}}catch(e){js=o&&o.js}
  if(js)try{new Function(js)()}catch(e){console.warn("arcade",e)}})();
})();

/* رقعة ١٩: «العب مع العائلة» عالتلفزيون (modules/tvplay.js). بتبيّن بس بالنسخ يلي فيها دعم التلفزيون (canTv، من النسخة 8) وبالعربي. لتحديثها: كبّر V و patchV */
(function(){
 if(window.__tvL||(window.LANG&&LANG!=="ar"))return;
 try{if(!window.AppInventor||typeof AppInventor.canTv!=="function"||!AppInventor.canTv())return}catch(e){return}
 window.__tvL=1;var V=7,K="M:modules/tvplay.js";
 (async function(){var o=null,js;try{o=await dbGet(K)}catch(e){}
  if(o&&o.v===V)js=o.js;
  else try{var r=await fetch(LV_BASE+"modules/tvplay.js?v="+V,{cache:"no-store"});if(!r.ok)throw 0;js=await r.text();try{await dbPut(K,{v:V,js:js})}catch(e){}}catch(e){js=o&&o.js}
  if(js)try{new Function(js)()}catch(e){console.warn("tvplay",e)}})();
})();

/* رقعة ٢٠: ألعاب السرعة ما عاد تعلق بعد انتهاء الوقت. كانت نافذة النتيجة بتتسكّر بكبسة برّاها (أو نافذة «مستوى جديد» بتاخد محلّها)، وبيضل اللاعب بلعبة واقفة. للكل من 1 يناير 2027 */
(function(){
 if(window.__agFix)return;
 var m=document.getElementById("modal");if(!m||!window.modal||!window.closeM)return;window.__agFix=1;
 var last="",md=window.modal,cl=window.closeM,gt;
 function dead(){try{return window.curScr==="ag"&&(!AG||AG.stop)}catch(e){return false}}
 /* النتيجة بتطلع والإصبع لسا عم تكبس: نص ثانية بلا أزرار */
 window.modal=function(h){var r=md.apply(this,arguments);if(dead()){if(String(h).indexOf("agres")>=0)last=h;else if(String(h).indexOf("bage")>=0)last="";m.style.pointerEvents="none";clearTimeout(gt);gt=setTimeout(function(){m.style.pointerEvents=""},500)}return r};
 m.onclick=function(e){if(e.target===m&&!dead())window.closeM()};
 /* تسكّرت نافذة تانية واللعبة خالصة: منرجّع النتيجة، أو خطوة «تمرين العقل» */
 window.closeM=function(){var r=cl.apply(this,arguments);setTimeout(function(){if(!dead()||m.classList.contains("on"))return;try{if(BR){BR.i--;return brainNext()}}catch(e){}last?window.modal(last):go("arcade")},60);return r};
})();

/* رقعة ٢١: «أوجد المختلف» بتعبّي الشاشة كلها (كانت نصها). للكل من 1 يناير 2027. الرسمات من modules/odd.js (source/odd/cut.py)، وإذا ما نزلت بعد بيضل الإيموجي. لتحديثها: كبّر V و patchV */
(function(){
 if(window.__oddL)return;
 try{if(!GPLAY.odd)return}catch(e){return}
 window.__oddL=1;var st=document.createElement("style");
 st.textContent=".ogrid.of{width:calc(100% - 20px);max-width:none;margin:12px 0 0;padding:6px;gap:3px;height:100%;border-radius:24px;box-sizing:border-box;align-content:stretch}.ogrid.of span{aspect-ratio:auto;min-width:0;min-height:0;border-radius:14px;background-origin:content-box}.ogrid.of.im span{padding:3.5%;background:center/contain no-repeat content-box}.ogrid.of.im span.no{box-shadow:inset 0 0 0 40px #ffd6d688;background-color:#ffd6d6;background-clip:border-box}.ogrid.of.im span.hit{box-shadow:0 0 0 4px #43cf5f;transform:scale(1.15);background-color:#e3ffe0;background-clip:border-box}";document.head.appendChild(st);
 var V=1,K="M:modules/odd.js";
 (async function(){var o=null,js;try{o=await dbGet(K)}catch(e){}
  if(o&&o.v===V)js=o.js;
  else try{var r=await fetch(LV_BASE+"modules/odd.js?v="+V,{cache:"no-store"});if(!r.ok)throw 0;js=await r.text();try{await dbPut(K,{v:V,js:js})}catch(e){}}catch(e){js=o&&o.js}
  if(js)try{new Function(js)();GAMES.odd.d={en:"One picture is different… find it fast!",de:"Ein Bild ist anders… finde es schnell!"}[window.LANG]||"رسمة واحدة مختلفة… ابحث عنها بسرعة!";ODDI.forEach(function(t){t.forEach(function(p){p.forEach(function(u){(new Image).src=u})})})}catch(e){console.warn("odd",e)}})();
 function sh(a){a=a.slice();for(var i=a.length-1;i>0;i--){var j=xrnd(i+1),t=a[i];a[i]=a[j];a[j]=t}return a}
 GPLAY.odd=function(A){var I=window.ODDI?sh(ODDI[0]).slice(0,5).concat(sh(ODDI[1]).slice(0,5),sh(ODDI[2].concat(ODDI[1]))):null,found=0,off=function(){return!AG||AG.stop};
  function round(){var n=Math.min(6,3+Math.floor(found/2)),pair=I?I[found<I.length?found:5+(found-5)%(I.length-5)]:ODD[Math.min(ODD.length-1,xrnd(4)+Math.floor(found/2))],sw=xrnd(2),W=A.clientWidth-32,H=Math.min(A.clientHeight,innerHeight-A.getBoundingClientRect().top-6)-20,s=W/n,r=Math.max(n,Math.round((H-12)/s)),k=xrnd(n*r),h="";
   for(var i=0;i<n*r;i++){var c=i===k?pair[1-sw]:pair[sw];h+='<span data-o="'+(i===k?1:0)+'"'+(I?' style="background-image:var(--'+(i===k?"b":"a")+')">':">"+c)+"</span>"}
   A.innerHTML='<div class="ogrid of'+(I?" im":"")+'" style="'+(I?"--a:url("+pair[sw]+");--b:url("+pair[1-sw]+");":"")+"height:"+H+"px;grid-template-columns:repeat("+n+",1fr);grid-template-rows:repeat("+r+",1fr);font-size:"+Math.floor(Math.min(s,(H-12)/r)*.72)+'px">'+h+"</div>";
   A.querySelectorAll(".ogrid span").forEach(function(e){e.addEventListener("pointerdown",function(){if(off()||e.classList.contains("hit")||e.classList.contains("no"))return;var q=e.getBoundingClientRect(),a=A.getBoundingClientRect();
    if(e.dataset.o==="1"){found++;agAdd(1+Math.floor(found/4));beep(880,.08,"sine");e.classList.add("hit");setTimeout(function(){off()||round()},220)}
    else{boo();e.classList.add("no");AG.end-=2000;agFx(q.left-a.left,q.top-a.top,tL("-2 ث"),"bad")}})})}
  round()};
})();

/* رقعة ٢٢: بطاقة «العب مع العائلة، قريبًا» للنسخ المنشورة (يلي ما فيها canTv)، بتفتح شرح. ON=1 لتظهر للناس (وكبّر patchV) */
(function(){
 var ON=0;
 if(window.__tvS||!(ON||window.TV_SOON)||(window.LANG&&LANG!=="ar"))return;
 try{if(window.AppInventor&&AppInventor.canTv&&AppInventor.canTv())return}catch(e){}
 window.__tvS=1;var C="https://topstobe.com/tv/ch/",css=document.createElement("style");css.textContent=
  '#tvSoon{position:relative;width:100%;display:flex;align-items:center;gap:12px;min-height:118px;margin-top:14px;overflow:visible;background:linear-gradient(135deg,#2f9bf5,#1b62c9)!important}#tvSoon svg{width:112px;flex:none}#tvSoon .nw{position:absolute;top:-12px;inset-inline-end:14px;background:linear-gradient(#ffd84a,#ffb31a);color:#162048;font-weight:900;font-size:16px;font-style:normal;border:2.5px solid var(--navy);border-radius:14px;padding:0 13px;transform:rotate(4deg);box-shadow:0 3px 0 var(--navy)}'
 +'.tvx svg{width:150px;display:block;margin:0 auto}.tvx p{font-weight:700;font-size:17px;line-height:1.55;color:#3c4770;margin:4px 0 10px}.tvx .s{text-align:start;font-weight:700;font-size:16px;line-height:1.45}.tvx .s div{display:flex;gap:10px;align-items:center;padding:7px 0;border-top:2px solid #e3ebf8}.tvx .s u{flex:none;width:32px;height:32px;line-height:29px;text-align:center;border-radius:50%;background:#ffd23c;border:2.5px solid var(--navy);text-decoration:none;font-weight:900}.tvx .g{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:8px 0 12px}.tvx .g span{font-weight:800;font-size:13.5px;line-height:1.25}.tvx .g img{display:block;height:46px;margin:0 auto 2px}.tvx .k{display:inline-block;background:#ffd23c;border:2.5px solid var(--navy);border-radius:14px;padding:1px 16px;font-weight:900;font-size:17px;margin-top:4px}';
 document.head.appendChild(css);
 function art(){var c=["tops","teta","sami"].map(function(a,i){return'<image href="av_'+a+'.webp" x="'+(22+i*28)+'" y="26" width="30" height="30"/>'}).join("");return'<svg viewBox="0 0 128 98" aria-hidden="true"><path d="M44 88h40l5 7H39z" fill="#162048"/><rect x="58" y="76" width="12" height="14" fill="#162048"/><rect x="5" y="6" width="118" height="74" rx="12" fill="#162048"/><rect x="11" y="12" width="106" height="62" rx="7" fill="#5cc0fa"/><path d="M11 58q26-14 53-4t53-2v15a7 7 0 0 1-7 7H18a7 7 0 0 1-7-7z" fill="#7ed46a"/>'+c+'<path d="M18 16h30l-10 14H16z" fill="#fff" opacity=".25"/></svg>'}
 window.tvSoon=function(){tap();modal('<div class="tvx">'+art()+'<h2 style="margin:4px 0 0">العب مع العائلة</h2><span class="k">قريبًا في تحديث جديد!</span><p style="margin-top:10px">سهرة ألعاب على شاشة التلفزيون، وكل واحد يلعب من هاتفه!</p><div class="s"><div><u>1</u>اعرض اللعبة على التلفزيون من هاتفك</div><div><u>2</u>الباقون يمسحون المربع بكاميراتهم، بلا تحميل</div><div><u>3</u>اختاروا شخصياتكم… وابدؤوا اللعب!</div></div><div class="g">'
  +[["r_q","سؤال وجواب"],["r_g","خمّن الأكلة"],["r_l","من الكذّاب؟"],["r_t","شد الحبل"],["r_d","ارسم وصوّت"],["r_b","القنبلة"]].map(function(x){return'<span><img src="'+C+x[0]+'.webp" alt="" onerror="this.remove()">'+x[1]+"</span>"}).join("")+'</div><button class="btn green" style="width:100%" onclick="tap();closeM()">متشوقون!</button></div>')};
 function card(){var g=document.querySelector("#home .games"),h=g&&g.querySelector(".g4");if(!h||document.getElementById("tvSoon"))return;var d=document.createElement("div");d.className="game";d.id="tvSoon";d.onclick=tvSoon;d.innerHTML=art()+'<div style="flex:1"><h3>العب مع العائلة</h3><p>على شاشة التلفزيون 📺</p></div><i class="nw">قريبًا</i>';h.parentNode.insertBefore(d,h)}
 var g0=window.go;window.go=function(id){var r=g0.apply(this,arguments);if(id==="home"){card();setTimeout(card,200)}return r};
 card();[600,2200].forEach(function(t){setTimeout(card,t)});
})();
