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

/* رقعة ٦: بطاقة «اختبر معلوماتك» تحت بانر عصاير تيتا (بتفتح القسم الأونلاين quiz) */
(function(){
 if(window.__qzCard)return;window.__qzCard=1;
 var st=document.createElement("style");st.id="qzCardCss";
 st.textContent='#soonBox .sc[onclick*="\'quiz\'"]{display:none}'
 +'.game.qzc{background:linear-gradient(135deg,#ffcf5c,#f5a623 55%,#e07b12)}.game.qzc .ic{font-size:46px}';
 document.head.appendChild(st);
 function draw(){var g=document.querySelector("#home .games");if(!g||document.getElementById("qzCard"))return;
  var d=document.createElement("div");d.id="qzCard";d.className="game qzc";d.onclick=function(){if(window.soonTap)soonTap("quiz")};
  d.innerHTML='<div class="ic">🏆</div><div style="flex:1"><h3>اختبر معلوماتك</h3><p>6 أسئلة من السهل للمستحيل ⏱️</p></div><span class="tag">جديد!</span>';
  var after=document.getElementById("jzBan");if(after&&after.parentNode===g)g.insertBefore(d,after.nextSibling);else g.insertBefore(d,g.firstChild)}
 draw();
})();
