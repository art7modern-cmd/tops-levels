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
