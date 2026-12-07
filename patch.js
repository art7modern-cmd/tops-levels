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
 var B=LV_BASE+"modules/juice/img/";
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
  d.innerHTML='<div class="jzl"><img src="'+B+'logo_badge.webp" alt=""><b>عصاير تيتا</b></div><div style="flex:1;position:relative"><h3>عصاير تيتا</h3><p>رتّب العصير بالقزايز! 🧃</p></div><span class="jzn">جديد!</span>';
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

/* رقعة ٧: زر «بطاقاتي ✍️» تحت «مكتبتي» بالرئيسية (بيفتح القسم الأونلاين cards) */
(function(){
 if(window.__cdBtn)return;window.__cdBtn=1;
 var st=document.createElement("style");st.id="cdBtnCss";
 st.textContent='#soonBox .sc[onclick*="\'cards\'"]{display:none}'
 +'#home .greet{min-height:222px!important}'
 +'#home .mailb.cdb{top:166px;font-size:23px;overflow:visible;animation:none;display:grid;place-items:center;padding:0}'
 +'.cdb>b{display:block;line-height:1;animation:cdw 3.2s ease-in-out infinite;transform-origin:70% 80%}'
 +'@keyframes cdw{0%,70%,100%{transform:rotate(0)}78%{transform:rotate(-16deg)}86%{transform:rotate(10deg)}93%{transform:rotate(-4deg)}}'
 +'.cdb span{position:absolute;left:50%;top:100%;transform:translateX(-50%);margin-top:2px;font-size:11px;font-weight:800;color:var(--navy);white-space:nowrap;background:#fff;border:1.5px solid var(--navy);border-radius:8px;padding:0 5px;line-height:1.35}'
 +'.cdb i{position:absolute;top:-7px;right:-9px;background:linear-gradient(#ff6b5a,#e0352a);color:#fff;font-style:normal;font-weight:900;font-size:10px;line-height:1;border:1.5px solid var(--navy);border-radius:8px;padding:2px 4px;animation:jzpulse 1.4s ease-in-out infinite}';
 document.head.appendChild(st);
 function add(){var g=document.querySelector("#home .greet");if(!g||g.querySelector(".cdb"))return;
  var b=document.createElement("button");b.className="mailb cdb";b.setAttribute("aria-label","بطاقاتي");
  var seen=false;try{seen=!!localStorage.getItem("tops_cd_seen")}catch(e){}
  b.innerHTML='<b>✍️</b><span>بطاقاتي</span>'+(seen?'':'<i>جديد</i>');
  b.onclick=function(){if(typeof soonTap==="function")soonTap("cards")};
  var mk=g.querySelector(".makb");if(mk&&mk.nextSibling)g.insertBefore(b,mk.nextSibling);else g.appendChild(b)}
 add();setTimeout(add,1500);
})();
