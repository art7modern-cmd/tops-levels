/* صيد الجواب بجو الفضاء. المصدر source/arcade/math.js (بيستعمل ARC من balloon.js) */
(function(){
 if(!window.ARC||window.__arcM)return;window.__arcM=1;
 var P=ARC.P,S=ARC.S;
 function css(){if(document.getElementById("mqCss"))return;var s=document.createElement("style");s.id="mqCss";s.textContent=
  "#ag.mq2{background:#16307a url("+P.space+") center bottom/cover no-repeat;padding-bottom:0}#ag.mq2 .agA{background:none;display:block}"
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
