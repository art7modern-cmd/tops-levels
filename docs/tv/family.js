/* افتتاحية العيلة (10 ثواني): بعد نزلة الشعار بتنطّ الشخصيات على الإيقاع. الموسيقى sfx/intro.mp3
   كل الحركة WAAPI من نفس اللحظة، فبتنعرض حيّة وبتتصوّر فيديو (source/tv/film.py). بترجّع المدة بالميلي */
var FAM=[["jiddo",122,290,"l"],["teta",296,278,"d"],["dad",468,302,"d"],["mom",810,298,"d"],["sami",984,252,"s"],["lulu",1154,226,"b"]];
function family(S){
 var B=[2700,3200,3700,4200,4700,5200],T=6200,F=10200,END=11300,E="cubic-bezier(.2,.8,.3,1)",IN="cubic-bezier(.6,0,1,.7)";
 function el(c,h,css){var d=document.createElement("div");d.className="fm "+c;d.style.cssText=css||"";d.innerHTML=h||"";S.appendChild(d);return d}
 function an(e,k,o){o.fill=o.fill||"both";return e.animate(k,o)}
 function pop(x,y,n,at,r,big){for(var i=0;i<n;i++){var a=i/n*6.283+Math.random()*.5,q=r*(.55+Math.random()*.6),X=Math.cos(a)*q,Y=Math.sin(a)*q*.75-30,z=Math.random()*700-350,d=el("bf","","left:"+x+"px;top:"+y+"px;opacity:0;background:"+["#ffc928","#ee2f45","#2f8ff0","#27ad50","#b06bff","#fff","#ff8a3d"][i%7]);
  an(d,[{transform:"scale(.2)",opacity:1,easing:"cubic-bezier(.1,.75,.3,1)"},{transform:"translate("+X+"px,"+Y+"px) rotate("+z+"deg)",opacity:1,offset:.36,easing:"cubic-bezier(.4,0,.8,.6)"},{transform:"translate("+X*1.2+"px,"+(Y+(big?420:170))+"px) rotate("+z*2+"deg) scale(.7)",opacity:0}],{delay:at,duration:big?2300:1100,fill:"forwards"})}}
 function hop(e,at,h,d){an(e,[{transform:"none"},{transform:"scale(1.09,.9)",offset:.16},{transform:"translateY(-"+h+"px) scale(.95,1.07)",offset:.48,easing:"ease-in"},{transform:"scale(1.09,.9)",offset:.82},{transform:"none"}],{delay:at,duration:d||460,easing:"ease-out",fill:"none"})}
 /* الشعار بيطلع لفوق وبيصغر */
 var lg=document.getElementById("lg");an(lg,[{transform:"none"},{transform:"scale(1.05,.93)",offset:.2,easing:"cubic-bezier(.3,0,.2,1)"},{transform:"translateY(-128px) scale(.56)"}],{delay:2150,duration:560});
 var u=lg.querySelector("u");u&&an(u,[{opacity:1},{opacity:0}],{delay:2150,duration:200,fill:"forwards"});
 /* العيلة: كل واحد بدخلة شكل */
 FAM.forEach(function(f,i){var at=B[i]-330,w=el("fmp",'<div><img src="ch/'+f[0]+'.webp" style="height:'+f[2]+'px"></div>',"left:"+(f[1]-150)+"px;opacity:0"),c=w.firstChild,s=el("fms","","left:"+(f[1]-70)+"px;opacity:0"),k;
  an(w,[{opacity:1},{opacity:1}],{delay:at,duration:1,fill:"forwards"});
  if(f[3]==="l")k=[{transform:"translate(-330px,20px) rotate(-26deg)"},{transform:"translate(-120px,-150px) rotate(-10deg)",offset:.5,easing:IN},{transform:"none",offset:1}];
  else if(f[3]==="s")k=[{transform:"translate(420px,60px) rotate(300deg)"},{transform:"translate(140px,-230px) rotate(130deg)",offset:.55,easing:IN},{transform:"none"}];
  else if(f[3]==="b")k=[{transform:"translate(260px,0)"},{transform:"translate(190px,-130px)",offset:.3},{transform:"translate(120px,0) scale(1.1,.85)",offset:.55},{transform:"translate(55px,-90px)",offset:.78,easing:IN},{transform:"none"}];
  else k=[{transform:"translateY(330px)"},{transform:"translateY(-72px) scale(.92,1.1)",offset:.6,easing:IN},{transform:"none"}];
  var du=f[3]==="b"?760:f[3]==="s"?620:480;an(w,k,{delay:B[i]-du,duration:du,easing:"ease-out",fill:"backwards"});w.getAnimations&&0;
  if(du>330)an(w,[{opacity:1},{opacity:1}],{delay:B[i]-du,duration:1,fill:"forwards"});
  an(c,[{transform:"scale(1.26,.7)"},{transform:"scale(.88,1.15)",offset:.35},{transform:"scale(1.07,.94)",offset:.65},{transform:"none"}],{delay:B[i],duration:430,easing:E,fill:"none"});
  pop(f[1],560,9,B[i],120);an(s,[{opacity:0},{opacity:1}],{delay:B[i]-80,duration:120});
  /* لما بينزل توبس الكل بيطير شوي، وبعدها رقصة بالدور وقفزة أخيرة */
  hop(c,T+20+Math.abs(f[1]-640)*.18,46,420);
  for(var b=0;b<5;b++)hop(c,7200+b*500-60+(i%2?250:0),b%2?26:34,420);hop(c,F-230,82,700)});
 /* توبس من فوق بالنص */
 var tp=el("fmt",'<div><img src="ch/host.webp"></div>',"opacity:0"),tc=tp.firstChild,ts=el("fms","","left:560px;top:634px;width:160px;opacity:0;z-index:2");
 an(tp,[{opacity:1},{opacity:1}],{delay:T-300,duration:1,fill:"forwards"});an(tp,[{transform:"translateY(-760px) scale(.86,1.16)"},{transform:"none"}],{delay:T-240,duration:240,easing:IN,fill:"backwards"});
 an(ts,[{opacity:0,transform:"scale(.3)"},{opacity:1,transform:"none"}],{delay:T-200,duration:200});
 an(tc,[{transform:"scale(1.42,.56)"},{transform:"translateY(-34px) scale(.84,1.18)",offset:.34},{transform:"scale(1.1,.91)",offset:.6},{transform:"scale(.97,1.03)",offset:.8},{transform:"none"}],{delay:T,duration:620,easing:"ease-in-out",fill:"none"});
 pop(640,560,54,T,440,1);an(S,[{marginTop:0},{marginTop:"12px"},{marginTop:"-8px"},{marginTop:"5px"},{marginTop:0}],{delay:T,duration:340,fill:"none"});
 for(var b=0;b<5;b++)hop(tc,7200+b*500-60,20,420);hop(tc,F-230,90,700);
 /* العنوان */
 var t=el("fmn","<span>العب مع العائلة!</span>");an(t,[{transform:"scale(0) rotate(-8deg)",opacity:0},{transform:"scale(1.16) rotate(2deg)",opacity:1,offset:.6},{transform:"none",opacity:1}],{delay:6700,duration:460,easing:E});an(t,[{transform:"none"},{transform:"scale(1.12)"},{transform:"none"}],{delay:F-40,duration:420,fill:"none"});
 /* الشعار بيرقص معهم، ومفرقعات الختام */
 for(b=0;b<3;b++)an(lg.querySelector(".lw"),[{transform:"none"},{transform:"scale(1.06,.95)"},{transform:"none"}],{delay:7150+b*1000,duration:380,fill:"none"});
 pop(170,420,34,F,330,1);pop(1110,420,34,F,330,1);pop(640,250,40,F,420,1);
 return END}
/* العيلة بتنزل ورا الأرض وبيضل توبس يقدّم */
function familyOut(S){[].forEach.call(S.querySelectorAll(".fm"),function(e){var p=e.className.indexOf("fmp")>0;e.animate([{},p?{transform:"translateY(330px)"}:{opacity:0}],{duration:p?420:260,easing:"ease-in",fill:"forwards"})});var l=document.getElementById("lg");l&&l.getAnimations&&l.getAnimations().forEach(function(a){a.cancel()});setTimeout(function(){[].forEach.call(S.querySelectorAll(".fm"),function(e){e.remove()})},460)}
