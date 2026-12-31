/* «العب مع العائلة» داخل التطبيق: زر واحد ← اختيار الشاشة ← الموبايل يد. بيشتغل بس بالنسخ يلي فيها TvShow (AppInventor.canTv) */
(function(){
 if(window.__tvPlay)return;window.__tvPlay=1;
 var U="https://topstobe.com/tv/",LAN=0,st="",code="",w=null,tm=0;
 var css=document.createElement("style");css.textContent=
  '#tvW{position:absolute;inset:0;z-index:44;display:flex;flex-direction:column;background:#cfeaff url(https://topstobe.com/picks/img/hero_bg.webp) center/cover no-repeat;color:var(--navy)}'
 +'#tvW .tvh{display:flex;align-items:center;gap:10px;padding:calc(env(safe-area-inset-top) + 34px) 14px 6px;flex:none}#tvW .tvh b{flex:1;text-align:center;font-weight:900;font-size:22px}#tvW .tvh i{width:46px}'
 +'#tvW iframe{flex:1;width:100%;border:0;min-height:0;display:block}'
 +'#tvW .tvb{flex:1;min-height:0;overflow:auto;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:10px 20px 30px;gap:14px}#tvW .tvb h2{margin:0;font-weight:900;font-size:32px;line-height:1.3}#tvW .tvb p{margin:0;font-weight:700;font-size:18px;line-height:1.6;color:#3c4770}'
 +'#tvW .tvs{background:#fff;color:var(--navy);border:3px solid var(--navy);border-radius:26px;box-shadow:0 5px 0 var(--navy);padding:10px 16px;width:100%;max-width:400px;text-align:start;font-weight:700;font-size:18px;line-height:1.5}#tvW .tvs div{display:flex;gap:12px;align-items:center;padding:8px 0}#tvW .tvs div+div{border-top:2px dashed #d5deef}#tvW .tvs u{flex:none;width:34px;height:34px;line-height:31px;text-align:center;border-radius:50%;background:#ffd23c;border:2.5px solid var(--navy);text-decoration:none;font-weight:900}'
 +'#tvW .btn{width:100%;max-width:400px}#tvW small{font-size:15px;font-weight:700;opacity:.95}#tvW .art{width:min(250px,60vw)}'
 +'#tvCard{position:relative;width:100%;display:flex;align-items:center;gap:12px;min-height:126px;margin-top:30px;overflow:visible;background:linear-gradient(135deg,#ff9a3d,#f2433f)!important}#tvCard>img{width:152px;flex:none;margin:-30px -8px -14px -6px;filter:drop-shadow(0 5px 5px #16204855)}#tvCard .nw{position:absolute;top:-12px;inset-inline-end:14px;background:linear-gradient(#ff6b5a,#e0352a);color:#fff;font-weight:900;font-size:15px;font-style:normal;border:2.5px solid var(--navy);border-radius:14px;padding:0 11px;transform:rotate(4deg);box-shadow:0 3px 0 var(--navy)}';
 document.head.appendChild(css);
 function art(){var c=["tops","teta","sami"].map(function(a,i){return'<image href="av_'+a+'.webp" x="'+(22+i*28)+'" y="26" width="30" height="30"/>'}).join("");return'<svg class="art" viewBox="0 0 128 98" aria-hidden="true"><path d="M44 88h40l5 7H39z" fill="#162048"/><rect x="58" y="76" width="12" height="14" fill="#162048"/><rect x="5" y="6" width="118" height="74" rx="12" fill="#162048"/><rect x="11" y="12" width="106" height="62" rx="7" fill="#5cc0fa"/><path d="M11 58q26-14 53-4t53-2v15a7 7 0 0 1-7 7H18a7 7 0 0 1-7-7z" fill="#7ed46a"/>'+c+'<path d="M18 16h30l-10 14H16z" fill="#fff" opacity=".25"/></svg>'}
 /* النسخ يلي فيها سيرفر البيت: رسائل يد المضيف بتمر من هون (tv:net) والجواب tvNet */
 try{LAN=AppInventor.tvLan&&AppInventor.tvLan()?1:0}catch(e){}
 window.addEventListener("message",function(e){var f=w&&w.querySelector("iframe");if(LAN&&f&&e.source===f.contentWindow&&e.data&&typeof e.data.tvn==="string")ai("tv:net|"+e.data.tvn)});
 window.tvNet=function(s){var f=w&&w.querySelector("iframe");if(f)try{f.contentWindow.postMessage(s,"https://topstobe.com")}catch(e){}};
 function ai(m){try{AppInventor.setWebViewString(m)}catch(e){}}
 function draw(){if(!w)return;clearTimeout(tm);
  var hd='<div class="tvh"><div class="xbtn x" onclick="tvX()">✕</div><b>'+(st==="on"?"📺 أنت على التلفزيون":"العب مع العائلة")+'</b><i></i></div>';
  if(st==="on"&&code){w.innerHTML=hd+'<iframe src="'+U+'?host=1'+(LAN?'&lan=1':'')+'&t='+Date.now()+'#'+code+'" allow="autoplay"></iframe>';return}
  var b;
  if(st==="on")b='<div class="tvb">'+art()+'<h2>وصلنا! 🎉</h2><p>نجهّز الغرفة على الشاشة…</p></div>';
  else if(st==="wait"){b='<div class="tvb">'+art()+'<h2>ننتظر شاشتك…</h2><p>اختر اسم التلفزيون من القائمة.<br>قد يسألك التلفزيون: هل تسمح؟ اضغط «سماح».</p><button class="btn" onclick="tvGo()">افتح القائمة من جديد</button><small>لم تجد شاشتك؟ تأكد أن التلفزيون يعمل، وأنه على شبكة الواي فاي نفسها.</small></div>'}
  else if(st==="none"||st==="fail"||st==="net")b='<div class="tvb">'+art()+'<h2>'+(st==="net"?"لا يوجد إنترنت":"لم نستطع الوصول إلى الشاشة")+'</h2><p>'+(st==="net"?"تأكد من الإنترنت ثم جرّب مرة أخرى.":"جرّب مرة أخرى، أو افتح هذا العنوان على لابتوب أو جهاز لوحي:<br><b dir=\"ltr\">topstobe.com/tv</b>")+'</p><button class="btn green" onclick="tvGo()">جرّب مرة أخرى</button></div>';
  else b='<div class="tvb">'+art()+'<h2>السهرة على التلفزيون!</h2><div class="tvs"><div><u>1</u>شغّل التلفزيون، على نفس الواي فاي</div><div><u>2</u>اضغط الزر واختر شاشتك</div><div><u>3</u>الباقون يمسحون المربع بكاميراتهم ويلعبون معك، بلا تحميل</div></div><button class="btn green" style="font-size:24px" onclick="tvGo()">📺 اختر الشاشة</button><small>أسئلة، تخمين، ورسم… حتى 10 لاعبين</small></div>';
  w.innerHTML=hd+b}
 window.tvOpen=function(){tap();window.musicPause&&musicPause();if(!w){w=document.createElement("div");w.id="tvW";(document.getElementById("app")||document.body).appendChild(w);st="";code="";if(LAN)ai("tv:prep")}draw()};
 window.tvGo=function(){tap();ai("tv:start|"+U+"?app=1&t="+Date.now())};
 function shut(){if(w){w.remove();w=null}st="";code="";ai("tv:stop");window.musicResume&&musicResume()}
 window.tvShut=function(){closeM();shut()};
 window.tvX=function(){tap();if(st!=="on")return shut();modal('<div style="font-size:50px">📺</div><h2>إيقاف السهرة؟</h2><p style="font-weight:600;color:#6a7395;margin:6px 0 12px">ستتوقف اللعبة على التلفزيون عند الجميع.</p><div style="display:flex;gap:8px"><button class="btn white" style="flex:1" onclick="tap();closeM()">نكمل</button><button class="btn pink" style="flex:1" onclick="tvShut()">أوقف</button></div>')};
 window.tvEv=function(e){if(!w)return;if(e==="novoice")return toast("القارئ العربي غير موجود على هذا الهاتف. أضفه من إعدادات «تحويل النص إلى كلام» 🔊");if(e==="off"){if(st==="on"){st="";code="";draw();toast("انقطع الاتصال بالشاشة 📺")}return}if(st===e&&e==="on")return;st=e;draw()};
 window.tvMsg=function(m){try{m=JSON.parse(m)}catch(e){return}if(m.k==="code"&&/^[a-z0-9]{13}$/.test(m.c)&&m.c!==code&&w){code=m.c;st="on";draw()}};
 var gb=window.goBack;window.goBack=function(){var mo=document.getElementById("modal");if(w&&!(mo&&mo.classList.contains("on")))return tvX();return gb.apply(this,arguments)};
 function card(){var g=document.querySelector("#home .games"),h=g&&g.querySelector(".g4");if(!h||document.getElementById("tvCard"))return;var d=document.createElement("div");d.className="game";d.id="tvCard";d.onclick=tvOpen;d.innerHTML=(window.TVBTN?'<img src="'+TVBTN+'" alt="">':art())+'<div style="flex:1"><h3>العب مع العائلة</h3><p>على شاشة التلفزيون 📺</p></div><i class="nw">جديد!</i>';h.parentNode.insertBefore(d,h)}
 var g0=window.go;window.go=function(id){var r=g0.apply(this,arguments);if(id==="home"){card();setTimeout(card,200)}return r};
 card();[600,2200].forEach(function(t){setTimeout(card,t)});
})();
