/* فقّع البالونات بالرسم الجديد. المصدر source/arcade/balloon.js */
(function(){
 if(window.__arcB)return;window.__arcB=1;
 var NS={balloon:"b0 b1 b2 b3 b4 b5 gold ice coin gem star egg candy gift boom splat park",math:"p0 p1 p2 p3 screen rocket stars rock space"},V=1,P={},OK={};
 var B=window.ARC_BASE||LV_BASE+"modules/arcade/";
 Object.keys(NS).forEach(function(g){Promise.all(NS[g].split(" ").map(async function(n){if(window.ARC_IMG){P[n]=ARC_IMG[n];return}var k="A:arcade/"+n,o=null;try{o=await dbGet(k)}catch(e){}
  if(!o||o.v!==V||!o.b){var r=await fetch(B+n+".webp?v="+V);if(!r.ok)throw 0;o={v:V,b:await r.blob()};try{await dbPut(k,o)}catch(e){}}
  P[n]=URL.createObjectURL(o.b);var i=new Image();i.src=P[n];await i.decode()})).then(function(){OK[g]=1;if(g==="balloon")css();if(window.ARC)ARC.ready(g)}).catch(function(){})});
 function css(){var s=document.createElement("style");s.textContent=
  "#ag.bq{background:#93defe url("+P.park+") center bottom/cover no-repeat}#ag.bq .agA{background:none}"
 +".bq .bb{position:absolute;left:0;top:0;will-change:transform;touch-action:none;cursor:pointer}.bq .bb img{width:100%;display:block;pointer-events:none;transform-origin:50% 90%;animation:bbsw 2.2s ease-in-out infinite alternate}"
 +"@keyframes bbsw{from{transform:rotate(-5deg)}to{transform:rotate(5deg)}}"
 +".bq .bsh,.bq .bbm,.bq .bit,.bq .bcn{position:absolute;pointer-events:none;background-size:100% 100%}.bq .bbm{z-index:4}.bq .bsh{z-index:3}.bq .bit{z-index:6}.bq .bcn{z-index:5}"
 +".bq .bmeav .splat{background:url("+P.splat+") center/contain no-repeat;inset:-14px}"
 +".bq .bfr{position:absolute;inset:0;z-index:3;pointer-events:none;opacity:0;transition:opacity .35s;box-shadow:inset 0 0 90px 30px #d9f6ff;background:#9fe4ff33}.bq .bfr.on{opacity:1}"
 +"#ag.bq{padding-bottom:0}.bq .agfx{font-size:32px;z-index:7;direction:ltr}";document.head.appendChild(s)}
 /* أصوات من ضجيج مفلتر ونقرات خشب، بلا صفير إلكتروني */
 var nb=null;
 function ctx(){if(!opts.sound)return null;try{AC=AC||new(window.AudioContext||window.webkitAudioContext)();if(AC.state==="suspended")AC.resume();
  if(!nb){nb=AC.createBuffer(1,AC.sampleRate*.5,AC.sampleRate);var d=nb.getChannelData(0);for(var i=0;i<d.length;i++)d[i]=Math.random()*2-1}return AC}catch(e){return null}}
 function noise(f0,f1,d,v,q,type,at){var a=ctx();if(!a)return;var t=a.currentTime+(at||0),s=a.createBufferSource(),f=a.createBiquadFilter(),g=a.createGain();s.buffer=nb;f.type=type||"bandpass";f.Q.value=q||.8;f.frequency.setValueAtTime(f0,t);f.frequency.exponentialRampToValueAtTime(f1,t+d);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+d);s.connect(f);f.connect(g);g.connect(a.destination);s.start(t,Math.random()*.2);s.stop(t+d+.02)}
 function wood(f,v,at){var a=ctx();if(!a)return;[[1,1,.22],[3.93,.28,.08],[9.2,.1,.04]].forEach(function(p){var t=a.currentTime+(at||0),o=a.createOscillator(),g=a.createGain();o.frequency.value=f*p[0];g.gain.setValueAtTime(.0001,t);g.gain.linearRampToValueAtTime(v*p[1],t+.004);g.gain.exponentialRampToValueAtTime(.0001,t+p[2]);o.connect(g);g.connect(a.destination);o.start(t);o.stop(t+p[2]+.02)})}
 var pit=[523,587,659,784,880];
 var S={pop:function(){noise(2600,500,.09,.55,.6);noise(240,90,.08,.5,1,"lowpass")},coin:function(i){wood(pit[i%5],.16,.05)},big:function(){[0,1,2,3].forEach(function(i){wood(pit[i+1],.17,.05+i*.07)})},egg:function(){noise(900,180,.22,.5,2.5,"lowpass");noise(500,1400,.12,.18,4,"bandpass",.06)},ice:function(){noise(7000,3500,.4,.16,3);wood(1318,.08);wood(1568,.07,.08)}};
 var old=GPLAY.balloon,st0=window.agStart;
 window.agStart=function(k){var r=st0.apply(this,arguments);document.getElementById("ag").classList.toggle("bq",k==="balloon"&&!!OK.balloon);document.getElementById("ag").classList.toggle("mq2",k==="math"&&!!OK.math);return r};
 window.ARC={P:P,OK:OK,S:S,noise:noise,wood:wood,ready:function(){}};
 var WG=["50% 48%,20% -5%,60% -5%","50% 48%,60% -5%,105% 10%","50% 48%,105% 10%,105% 60%","50% 48%,105% 60%,70% 90%","50% 48%,70% 90%,30% 90%","50% 48%,30% 90%,-5% 60%","50% 48%,-5% 60%,-5% 10%","50% 48%,-5% 10%,20% -5%"],DR=[[-.2,-1],[.55,-.9],[1,-.1],[.8,.6],[0,1],[-.8,.6],[-1,-.1],[-.55,-.9]];
 GPLAY.balloon=function(A){if(!document.getElementById("ag").classList.contains("bq"))return old(A);
  var p=players[cur],dbl=0,slow=0,list=[],n=0,combo=0;
  A.innerHTML='<div class="bfr"></div><div class="bme"><div class="bmeav">'+pav(p.av,p.fr)+'<span class="splat"></span></div></div><div class="bx2">'+(window.tL||String)("⭐ نقاط مضاعفة!")+'</div>';
  var off=function(){return !AG||AG.stop},el=function(c,css){var d=document.createElement("div");d.className=c;d.style.cssText=css;A.appendChild(d);return d};
  var T=[["coin",52,1],["gem",9,5],["star",7,0],["egg",17,-5],["candy",8,3],["gift",7,0]];
  function spawn(){if(off())return;n++;var r=xrnd(100),t=T[0],i,k="b"+xrnd(6);for(i=0;i<T.length;i++){if(r<T[i][1]){t=T[i];break}r-=T[i][1]}
   if(n%23===12){t=["gold"];k="gold"}else if(n%19===8){t=["ice"];k="ice"}
   var w=70+xrnd(20),b=document.createElement("div"),W=A.clientWidth;b.className="bb";b.style.width=w+"px";b.innerHTML='<img src="'+P[k]+'" alt="" style="animation-delay:-'+xrnd(20)/10+'s">';
   var o={el:b,k:k,t:t,wd:w,x:12+xrnd(Math.max(10,W-w-24)),y:A.clientHeight+10,v:70+xrnd(55)+Math.min(80,(AG.t-AG.left)*2.2),w:xrnd(628)/100};
   b.style.transform="translate("+o.x+"px,"+o.y+"px)";b.addEventListener("pointerdown",function(e){e.preventDefault();if(o.dead||off())return;o.dead=1;pop(o)});A.insertBefore(b,A.querySelector(".bme"));list.push(o)}
  function pop(o){var w=o.wd,h=w*1.43,x=o.cx!=null?o.cx:o.x,y=o.y,cx=x+w/2,cy=y+h*.42;
   /* بينضغط لحظة وبعدها بيفقع */
   o.el.firstChild.style.animation="none";o.el.firstChild.animate([{transform:"scale(1)"},{transform:"scale(1.16,.88)"},{transform:"scale(1.2)"}],{duration:80,fill:"forwards"});
   setTimeout(function(){i=list.indexOf(o);if(i>=0)list.splice(i,1);o.el.remove();if(!A.isConnected)return;S.pop();
    var s=w*1.35,bm=el("bbm","left:"+(cx-s/2)+"px;top:"+(cy-s/2)+"px;width:"+s+"px;height:"+s+"px;background-image:url("+P.boom+")");bm.animate([{transform:"scale(.3) rotate(0)",opacity:1},{transform:"scale(1) rotate(12deg)",opacity:1,offset:.4},{transform:"scale(1.12) rotate(16deg)",opacity:0}],{duration:260}).onfinish=function(){bm.remove()};
    WG.forEach(function(g,j){var d=el("bsh","left:"+x+"px;top:"+y+"px;width:"+w+"px;height:"+h+"px;background-image:url("+P[o.k]+");clip-path:polygon("+g+");transform-origin:"+(50+DR[j][0]*30)+"% "+(45+DR[j][1]*28)+"%"),f=45+xrnd(35);
     d.animate([{transform:"translate(0,0) scale(1.1)",opacity:1},{transform:"translate("+DR[j][0]*f+"px,"+DR[j][1]*f+"px) rotate("+(xrnd(240)-120)+"deg) scale(.7)",opacity:1,offset:.5},{transform:"translate("+DR[j][0]*f*1.3+"px,"+(DR[j][1]*f+90)+"px) rotate("+(xrnd(480)-240)+"deg) scale(.45)",opacity:0}],{duration:620,easing:"cubic-bezier(.15,.7,.5,1)"}).onfinish=function(){d.remove()}});
    give(o,cx,cy)},75);var i}
  function item(k,x,y,s,to,ms){var d=el("bit","left:"+(x-s/2)+"px;top:"+(y-s/2)+"px;width:"+s+"px;height:"+s+"px;background:url("+P[k]+") center/contain no-repeat");
   d.animate([{transform:"scale(.2)"},{transform:"scale(1.25)",offset:.25},{transform:"scale(1)",offset:.45},{transform:to||"translateY(-70px) scale(.8)",opacity:to?1:0}],{duration:ms||750,easing:"ease-out"}).onfinish=function(){d.remove()}}
  function toMe(x,y){var av=A.querySelector(".bmeav");if(!av)return"";var r=av.getBoundingClientRect(),a=A.getBoundingClientRect();return "translate("+(r.left-a.left+r.width/2-x)+"px,"+(r.top-a.top+r.height/2-y)+"px) rotate(540deg) scale(1.2)"}
  function give(o,x,y){var k=o.t[0],v=o.t[2];
   if(k==="egg"){combo=0;agAdd(v);agFx(x-14,y-20,AR(v),"bad");item("egg",x,y,58,toMe(x,y),620);setTimeout(function(){var a=A.querySelector(".bmeav");if(!a||off())return;S.egg();a.classList.remove("hit");void a.offsetWidth;a.classList.add("hit")},560);return}
   if(k==="star"){dbl=Date.now()+5000;item(k,x,y,66);S.big();var q=A.querySelector(".bx2");q.classList.add("on");setTimeout(function(){if(Date.now()>=dbl-30)q.classList.remove("on")},5000);return}
   if(k==="ice"){slow=Date.now()+4500;S.ice();var f=A.querySelector(".bfr");f.classList.add("on");setTimeout(function(){f.classList.remove("on")},4500);agFx(x-20,y-10,"❄️","gold");return}
   if(k==="gold"){S.big();for(var i=0;i<10;i++)(function(i){setTimeout(function(){if(off())return;var c=30+xrnd(12),d=el("bcn","left:"+(10+xrnd(Math.max(20,A.clientWidth-60)))+"px;top:-50px;width:"+c+"px;height:"+c+"px;background-image:url("+P.coin+")");d.animate([{transform:"translateY(0) rotate(0)"},{transform:"translateY("+(A.clientHeight+60)+"px) rotate("+(xrnd(720)-360)+"deg)"}],{duration:1100,easing:"ease-in"}).onfinish=function(){d.remove()};agAdd(1);S.coin(i)},i*110)})(i);agFx(x-30,y-10,"+"+AR(10),"gold");return}
   if(k==="gift"){item(k,x,y,66);S.big();if(xrnd(2)){AG.end+=5000;AG.t=Math.max(AG.t,(AG.end-Date.now())/1000);agFx(x-30,y-10,"+"+AR(5)+" ⏱️","gold")}else{agAdd(8);agFx(x-20,y-10,"+"+AR(8),"gold")}return}
   v*=Date.now()<dbl?2:1;agAdd(v);item(k,x,y,k==="coin"?48:58);S.coin(combo++);if(k!=="coin")S.big();agFx(x+12,y-16,"+"+AR(v),"good")}
  var last=performance.now();
  (function loop(now){if(off())return;var dt=Math.min(.05,Math.max(0,(now||last)-last)/1000);last=now||last;var sl=Date.now()<slow?.35:1;
   for(var i=list.length-1;i>=0;i--){var o=list[i];if(o.dead)continue;o.y-=o.v*dt*sl;o.w+=dt*2*sl;o.cx=o.x+Math.sin(o.w)*10;o.el.style.transform="translate("+o.cx+"px,"+o.y+"px)";if(o.y<-150){o.el.remove();list.splice(i,1)}}
   AG.raf2=requestAnimationFrame(loop)})();
  spawn();AG.timers.push(setInterval(function(){if(Date.now()<slow&&xrnd(2))return;spawn();if(AG.t-AG.left>15&&xrnd(2))spawn()},620))};
})();

/* صيد الجواب بجو الفضاء. المصدر source/arcade/math.js (بيستعمل ARC من balloon.js) */
(function(){
 if(!window.ARC||window.__arcM)return;window.__arcM=1;
 var P=ARC.P,S=ARC.S;
 function css(){if(document.getElementById("mqCss"))return;var s=document.createElement("style");s.id="mqCss";s.textContent=
  "#ag.mq2{background:#16307a url("+P.space+") center bottom/cover no-repeat;padding-bottom:0}#ag.mq2 .agA{background:none}"
 +".mq2 .ms{position:absolute;top:14px;left:50%;width:min(312px,82%);aspect-ratio:387/262;transform:translateX(-50%);background:url("+P.screen+") center/100% 100% no-repeat;display:flex;align-items:center;justify-content:center;z-index:2}"
 +".mq2 .ms.bad{animation:mqbad .4s}@keyframes mqbad{20%,60%{transform:translateX(calc(-50% - 8px))}40%,80%{transform:translateX(calc(-50% + 8px))}}.mq2 .ms bdi{font-weight:900;font-size:min(48px,12.4vw);line-height:1;color:var(--navy);white-space:nowrap}.mq2 .ms bdi.l{font-size:min(38px,9.8vw)}.mq2 .ms bdi i{font-style:normal;unicode-bidi:isolate;color:#f0641e}.mq2 .ms bdi.go{animation:mqin .28s cubic-bezier(.3,1.6,.5,1)}@keyframes mqin{from{transform:scale(.4);opacity:0}}"
 +".mq2 .mp{position:absolute;left:50%;transform:translateX(-50%);top:236px;width:min(330px,88%);display:grid;grid-template-columns:1fr 1fr;justify-items:center;gap:8px 0;z-index:3}"
 +".mq2 .pl{position:relative;width:min(140px,36vw);aspect-ratio:1;border:0;padding:0;background:none;font:inherit;cursor:pointer;touch-action:none;animation:mqin .32s cubic-bezier(.3,1.5,.5,1) backwards;animation-delay:var(--d)}"
 +".mq2 .pl>span{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:center/contain no-repeat;animation:mqfl 2.6s ease-in-out infinite alternate;animation-delay:var(--e);filter:drop-shadow(0 0 12px #ffffff40)}@keyframes mqfl{from{transform:translateY(-4px)}to{transform:translateY(5px)}}"
 +".mq2 .pl b{font-weight:900;font-size:46px;line-height:1;color:#fff;text-shadow:2.5px 0 0 var(--navy),-2.5px 0 0 var(--navy),0 2.5px 0 var(--navy),0 -2.5px 0 var(--navy),1.8px 1.8px 0 var(--navy),-1.8px 1.8px 0 var(--navy),1.8px -1.8px 0 var(--navy),-1.8px -1.8px 0 var(--navy),0 5px 0 #16204866}"
 +".mq2 .pl.no{pointer-events:none;animation:avshake .4s}.mq2 .pl.no b{opacity:.55}"
 +".mq2 .rk{position:absolute;bottom:7.2%;left:50%;width:62px;margin-left:-31px;z-index:4;pointer-events:none}.mq2 .rk img{width:100%;display:block;position:relative;z-index:1}"
 +".mq2 .rk u{position:absolute;left:50%;bottom:-9px;width:20px;margin-left:-10px;height:0;border-radius:40% 40% 50% 50%/20% 20% 80% 80%;background:linear-gradient(#fff6b0,#ffb52b 45%,#ff6a1a);transform-origin:50% 0;transition:height .2s;animation:mqfi .13s linear infinite alternate}@keyframes mqfi{to{transform:scaleX(.8) scaleY(1.18)}}"
 +".mq2 .mfu{position:absolute;bottom:2.2%;left:50%;transform:translateX(-50%);display:flex;gap:6px;z-index:4;direction:ltr}.mq2 .mfu i{width:17px;height:17px;border-radius:50%;border:2.5px solid var(--navy);background:#ffffffb0}.mq2 .mfu i.on{background:linear-gradient(#ffe66e,#ffab1c);box-shadow:0 0 10px #ffd23c}"
 +".mq2 .sb{position:absolute;pointer-events:none;z-index:6;background:url("+P.stars+") center/contain no-repeat}.mq2 .agfx{direction:ltr;font-size:32px;z-index:7}";document.head.appendChild(s)}
 if(ARC.OK.math)css();else ARC.ready=function(g){if(g==="math")css()};
 var old=GPLAY.math;
 GPLAY.math=function(A){if(!document.getElementById("ag").classList.contains("mq2"))return old(A);css();
  var n=0,streak=0,fuel=0,lock=0,br=AG.brain,off=function(){return !AG||AG.stop};
  A.innerHTML='<div class="ms"></div><div class="mp"></div><div class="rk"><u></u><img src="'+P.rocket+'" alt=""></div><div class="mfu">'+"<i></i>".repeat(5)+'</div>';
  var ms=A.querySelector(".ms"),mp=A.querySelector(".mp"),rk=A.querySelector(".rk"),fl=rk.querySelector("u");
  function gas(){A.querySelectorAll(".mfu i").forEach(function(e,i){e.classList.toggle("on",i<fuel)});fl.style.height=fuel?6+fuel*5+"px":"0"}
  function q(){if(off())return;lock=0;var lv=Math.floor(n/4),a,b,op,r,t,ask,Q='<i>'+(window.LANG&&LANG!=="ar"?"?":"؟")+'</i>';
   if(lv===0){a=1+xrnd(9);b=1+xrnd(9);op="+";r=a+b}
   else if(lv===1){a=5+xrnd(15);b=1+xrnd(a-1);op=xrnd(2)?"+":"−";r=op==="+"?a+b:a-b}
   else if(lv===2){a=2+xrnd(8);b=2+xrnd(8);op="×";r=a*b}
   else{t=xrnd(3);if(t===0){a=10+xrnd(40);b=10+xrnd(40);op="+";r=a+b}else if(t===1){b=2+xrnd(8);r=2+xrnd(9);a=b*r;op="÷"}else{a=3+xrnd(10);b=3+xrnd(10);op="×";r=a*b}}
   var h=AR(a)+" "+op+" "+AR(b)+" = "+Q;
   /* للشباب: بعد 16 جواب صح بيصير في «العدد الناقص» وعمليتين ورا بعض */
   if(lv>=4&&!br){t=xrnd(3);if(t===0){a=3+xrnd(9);r=3+xrnd(9);h=AR(a)+" × "+Q+" = "+AR(a*r)}else if(t===1){r=11+xrnd(50);a=r+10+xrnd(40);h=AR(a)+" − "+Q+" = "+AR(a-r)}else{a=2+xrnd(8);b=2+xrnd(8);t=1+xrnd(9);r=a*b+t;h=AR(a)+" × "+AR(b)+" + "+AR(t)+" = "+Q}}
   ms.innerHTML='<bdi dir="ltr" class="go'+(h.replace(/<.*?>/g,"").length>11?" l":"")+'">'+h+'</bdi>';
   var o=new Set([r]);while(o.size<4){var d=r+(xrnd(2)?1:-1)*(1+xrnd(Math.max(3,Math.round(r*.3))));if(d>=0)o.add(d)}
   mp.innerHTML="";var c=xshuf([0,1,2,3]);xshuf(Array.from(o)).forEach(function(v,i){var e=document.createElement("button");e.className="pl";e.style.setProperty("--d",i*.05+"s");e.style.setProperty("--e","-"+i*.7+"s");e.innerHTML='<span style="background-image:url('+P["p"+c[i]]+')"><b>'+AR(v)+'</b></span>';
    e.addEventListener("pointerdown",function(ev){ev.preventDefault();if(lock||off())return;hit(e,v===r)});mp.appendChild(e)})}
  function hit(e,ok){var x=e.getBoundingClientRect(),a=A.getBoundingClientRect(),cx=x.left-a.left+x.width/2,cy=x.top-a.top+x.height/2;
   if(!ok){streak=0;fuel=Math.max(0,fuel-1);gas();ARC.noise(700,160,.2,.5,1.2,"lowpass");e.classList.add("no");e.firstChild.style.backgroundImage="url("+P.rock+")";ms.classList.remove("bad");void ms.offsetWidth;ms.classList.add("bad");AG.end-=1500;agFx(cx-14,cy-50,"-1.5s","bad");return}
   lock=1;var lv=Math.min(4,Math.floor(n/4));n++;streak++;fuel++;var g=1+(streak>=5?1:0)+Math.floor(lv/2);agAdd(g);agFx(cx-12,cy-60,"+"+AR(g),"good");S.coin(streak-1);
   e.firstChild.animate([{transform:"scale(1)"},{transform:"scale(1.18)",offset:.3},{transform:"scale(.1)",opacity:0}],{duration:300,fill:"forwards"});
   var s=x.width*1.3,b=document.createElement("div");b.className="sb";b.style.cssText="left:"+(cx-s/2)+"px;top:"+(cy-s/2)+"px;width:"+s+"px;height:"+s+"px";A.appendChild(b);b.animate([{transform:"scale(.2)",opacity:1},{transform:"scale(1.05) rotate(10deg)",opacity:1,offset:.55},{transform:"scale(1.3) rotate(16deg)",opacity:0}],{duration:520,easing:"ease-out"}).onfinish=function(){b.remove()};
   gas();if(fuel>=5)fly();setTimeout(q,240)}
  function fly(){fuel=0;var r=rk.cloneNode(true),h=A.clientHeight;r.style.zIndex=5;r.querySelector("u").style.height="46px";A.appendChild(r);ARC.noise(300,900,1.1,.35,.7,"lowpass");S.big();
   r.animate([{transform:"translateY(0) rotate(0)"},{transform:"translateY(8px) rotate(-3deg)",offset:.12},{transform:"translateY(-"+(h+160)+"px) rotate(2deg)"}],{duration:1250,easing:"cubic-bezier(.5,0,.9,.5)"}).onfinish=function(){r.remove()};
   if(!br){agAdd(5);agFx(A.clientWidth/2-30,h*.72,"🚀 +"+AR(5),"gold")}
   rk.style.opacity=0;setTimeout(function(){if(!rk.isConnected)return;rk.style.opacity=1;rk.animate([{transform:"scale(0)"},{transform:"scale(1.1)",offset:.7},{transform:"scale(1)"}],{duration:300});gas()},900)}
  gas();q()};
})();
