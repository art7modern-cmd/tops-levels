/* شاشة التلفزيون: هي الحكم، والموبايلات أيادي بس */
(function(){
 $("tv").style.display="block";var S=$("sg"),PL=[],st="load",seq=0,cur={},net,TM,tick,T0,DUR,steps,si,bi=0,AC,nb,played=0,used={};
 var BASE=window.TV_URL||location.href.split("#")[0];
 function fit(){var w=innerWidth,h=innerHeight,k=Math.min(w/1280,h/720);S.style.transform=S.style.webkitTransform="translate("+(w-1280*k)/2+"px,"+(h-720*k)/2+"px) scale("+k+")"}onresize=fit;fit();
 try{used=JSON.parse(localStorage.getItem("tv_used")||"{}")}catch(e){}
 /* أصوات طبيعية: خشب وضجيج مفلتر */
 function ctx(){try{AC=AC||new(window.AudioContext||window.webkitAudioContext)();if(AC.state==="suspended")AC.resume();if(!nb){nb=AC.createBuffer(1,AC.sampleRate,AC.sampleRate);var d=nb.getChannelData(0);for(var i=0;i<d.length;i++)d[i]=Math.random()*2-1}return AC}catch(e){}}
 function wood(f,v,at){var a=ctx();if(!a)return;[[1,1,.35],[3.93,.28,.1],[9.2,.1,.04]].forEach(function(p){var t=a.currentTime+(at||0),o=a.createOscillator(),g=a.createGain();o.frequency.value=f*p[0];g.gain.setValueAtTime(.0001,t);g.gain.linearRampToValueAtTime(v*p[1],t+.004);g.gain.exponentialRampToValueAtTime(.0001,t+p[2]);o.connect(g);g.connect(a.destination);o.start(t);o.stop(t+p[2]+.05)})}
 function noise(f0,f1,d,v,at){var a=ctx();if(!a)return;var t=a.currentTime+(at||0),s=a.createBufferSource(),f=a.createBiquadFilter(),g=a.createGain();s.buffer=nb;f.type="bandpass";f.Q.value=.8;f.frequency.setValueAtTime(f0,t);f.frequency.exponentialRampToValueAtTime(f1,t+d);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+d);s.connect(f);f.connect(g);g.connect(a.destination);s.start(t);s.stop(t+d+.05)}
 var SN={join:function(){wood(659,.3);wood(880,.3,.1)},lock:function(){wood(440+R(4)*60,.2)},tock:function(){wood(330,.16)},good:function(){[523,659,784,1047].forEach(function(f,i){wood(f,.28,i*.08)})},drum:function(){for(var i=0;i<14;i++)noise(260,140,.09,.35+i*.03,i*.07)},clap:function(){for(var i=0;i<46;i++)noise(1500+R(1500),900,.05,.16+Math.random()*.2,Math.random()*1.9)},sw:function(){noise(400,2200,.28,.25)}};
 /* بث الحالة */
 function send(){net&&net.pub("p",cur)}
 function state(k,o){st=k;seq++;cur={s:seq,k:k,ad:adm(),vo:VO,pl:PL.map(function(p){return[p.id,p.av,p.sc]})};for(var i in o)cur[i]=o[i];send()}
 setInterval(function(){cur.ad=adm();send()},3000);
 /* الأدمن: صاحب البث من التطبيق، وإلا أول من انضم. إذا انقطع بيستلم غيره */
 var AD=null;function adm(){var p=AD&&P(AD);if(p&&Date.now()-p.t<20000)return AD;for(var i=0;i<PL.length;i++)if(PL[i].h&&Date.now()-PL[i].t<20000)return AD=PL[i].id;for(i=0;i<PL.length;i++)if(Date.now()-PL[i].t<15000)return AD=PL[i].id;return AD=PL.length?PL[0].id:null}
 /* القارئ: من التطبيق (TopsTV.say)، وإلا قارئ المتصفح إذا فيه عربي */
 var VO=1,sayN=0,sayF=null,sayT;function canSay(){if(!VO)return 0;try{if(window.TopsTV&&TopsTV.say)return TopsTV.canSay("ar")?1:0}catch(e){}try{return speechSynthesis.getVoices().some(function(v){return/^ar/i.test(v.lang)})?2:0}catch(e){return 0}}
 function say(t,f,max){var m=canSay(),n=++sayN;sayF=null;clearTimeout(sayT);if(!m){f&&f(0);return}sayF=f||null;t=t.replace(/[«»]/g,"").replace(/ـ/g,"").replace(/…/g,"، ");sayT=setTimeout(function(){sayDone(n)},max||9000);
  if(m===1)TopsTV.say(t,"ar",n);else{speechSynthesis.cancel();var u=new SpeechSynthesisUtterance(t);u.lang="ar";u.voice=speechSynthesis.getVoices().filter(function(v){return/^ar/i.test(v.lang)})[0];u.onend=u.onerror=function(){sayDone(n)};speechSynthesis.speak(u)}}
 function hush(){sayN++;sayF=null;clearTimeout(sayT);try{window.TopsTV&&TopsTV.hush?TopsTV.hush():speechSynthesis.cancel()}catch(e){}}
 window.sayDone=function(n){if(+n!==sayN)return;clearTimeout(sayT);var f=sayF;sayF=null;f&&f(1)};
 function nm(a){return AN[a]}function pk(a){return a[R(a.length)]}
 function P(id){for(var i=0;i<PL.length;i++)if(PL[i].id===id)return PL[i]}
 function bar(){var e=$("pl");if(!e)return;e.innerHTML=PL.map(function(p){return'<div class="pp'+(p.an!=null&&(st==="q"||st==="g"||st==="v")?" ok":"")+((p.rd||p.id===cur.ad)&&(st==="lobby"||st==="i")?" ok":"")+(Date.now()-p.t>15000?" off":"")+'" id="p_'+p.id+'">'+(p.id===cur.ad?'<svg class="kg" viewBox="0 0 40 26"><path d="M4 22L2 6l10 7L20 2l8 11 10-7-2 16z" fill="#ffd23c" stroke="#162048" stroke-width="3" stroke-linejoin="round"/></svg>':"")+'<img src="'+avI(p.av)+'"><b>'+(st==="lobby"||st==="i"?(p.rd||p.id===cur.ad?"جاهز":"…"):p.sc)+'</b></div>'}).join("")}
 function gain(){PL.forEach(function(p){if(p.gn){var e=$("p_"+p.id);if(e){var d=document.createElement("div");d.className="gn";d.textContent="+"+p.gn;e.appendChild(d)}}})}
 function top(t){return'<div id="top"><div class="rn">'+t+'</div><div class="tm" id="tm"></div><div class="tb"><i id="tb"></i></div></div>'}
 function clock(sec,end,each){clearInterval(tick);T0=Date.now();DUR=sec*1000;var last=99;S.classList.remove("hot");
  function f(){var l=Math.max(0,DUR-(Date.now()-T0)),n=Math.ceil(l/1000);if($("tm")){$("tm").textContent=n;$("tb").style.width=l/DUR*100+"%"}if(n!==last){last=n;if(n<=5&&n>0){S.classList.add("hot");SN.tock()}}if(each)each(1-l/DUR);if(!l){clearInterval(tick);S.classList.remove("hot");end()}}f();tick=setInterval(f,100)}
 var TF=null,PZ=0;function later(ms,f){clearTimeout(TM);TF=f;TM=setTimeout(function(){TF=null;f()},ms)}
 /* بعد النتيجة: منكمّل لما يخلص الكلام أو الوقت، أيهما أبعد. الأدمن بيقدر يسبق أو يوقف */
 function after(ms,t,f){var d=0,x=0,g=function(){if(d&&x&&!PZ){var q=TF;TF=null;q&&q()}};clearTimeout(TM);PZ=0;TF=f;TM=setTimeout(function(){d=1;g()},ms);t?say(t,function(){x=1;g()},7000):x=1}
 function live(){return PL.filter(function(p){return Date.now()-p.t<15000})}
 function allIn(){var L=live();return L.length&&L.every(function(p){return p.an!=null})}
 /* ---- اللوبي ---- */
 function lobby(){clearInterval(tick);clearTimeout(TM);PL.forEach(function(p){p.sc=0;p.an=null;p.rd=0});played=0;PZ=0;state("lobby",{});if(!PL.length)setTimeout(function(){if(st==="lobby"&&!PL.length)say("أهلًا بكم! وجّهوا كاميرا الهاتف إلى المربع، واختاروا شخصياتكم.")},1500);
  S.innerHTML='<img class="ab" src="../img/logo_tops.webp" style="right:70px;top:34px;height:120px"><div class="ab st" style="right:70px;top:164px;font-size:62px;line-height:1.2">العب مع العائلة</div><div class="ab" style="right:70px;top:256px;width:600px;font-size:29px;line-height:1.75;color:#fff;text-shadow:0 2px 0 #162048"><div>1. افتح كاميرا هاتفك ووجّهها إلى المربع</div><div>2. اختر شخصيتك من العائلة</div><div>3. عندما يجتمع الجميع، يبدأ صاحب التاج</div></div><div class="ab pan" id="qr" style="left:70px;top:46px;width:470px;height:470px;padding:26px"></div><div class="ab ce" id="jn" style="right:70px;top:432px;width:600px;font-size:30px;color:#fff;text-shadow:0 2px 0 #162048"></div><div id="pl"></div>';
  var q=qrcode(0,"M");q.addData(BASE.split("?")[0]+"#"+CODE);q.make();$("qr").innerHTML=q.createSvgTag({cellSize:4,margin:0,scalable:true});$("qr").firstChild.style.cssText="width:100%;height:100%;display:block";try{window.TopsTV&&TopsTV.toPhone(JSON.stringify({k:"code",c:CODE}))}catch(e){}lob()}
 function lob(){if(st!=="lobby")return;bar();$("jn").innerHTML=net&&net.ok?PL.length?'<div class="pop">انضمّ '+PL.length+(PL.length>1?" لاعبين":" لاعب")+'</div>':'<div class="bob">بانتظار اللاعبين…</div>':"نجهّز الغرفة…"}
 /* ---- ترتيب السهرة ---- */
 function start(){if(st!=="lobby"&&st!=="end")return;if(!PL.length)return;ctx();PL.forEach(function(p){p.sc=0});bi=0;steps=["q1","q1","q1","q2","g","g","g","d","q2","q3","q3"];si=-1;
  intro("الجولة الأولى","سؤال وجواب","الأسرع يحصل على نقاط أكثر",next)}
 function next(){si++;var k=steps[si];if(!k)return podium();if(k==="g"&&steps[si-1]!=="g")return intro("الجولة الثانية","خمّن الأكلة","الصورة تتضح شيئًا فشيئًا… من يعرفها أولًا؟",guess);if(k==="d")return draw();if(si&&k.charAt(0)==="q"&&steps[si-1]==="d")return intro("الجولة الأخيرة","النقاط مضاعفة!","كل شيء يمكن أن يتغيّر الآن",function(){bi=1;ask(k)});k==="g"?guess():ask(k)}
 var IF=null;function intro(a,b,c,f){PL.forEach(function(p){p.rd=0});IF=f;state("i",{a:a,b:b});SN.sw();say(b.replace(/[!؟]$/,"")+". "+c);S.innerHTML='<div class="ab ce" style="left:0;right:0;top:150px"><div style="font-size:38px;color:#ffe066;text-shadow:0 3px 0 #162048">'+a+'</div><div class="st pop" style="font-size:96px;line-height:1.3">'+b+'</div><div style="font-size:36px;color:#fff;text-shadow:0 3px 0 #162048">'+c+'</div></div><div class="ab ce" id="cd" style="left:0;right:0;top:470px;font-size:32px;color:#fff;text-shadow:0 2px 0 #162048"><span class="bob" style="display:inline-block">اضغطوا «جاهز» من هواتفكم</span></div><div id="pl"></div>';bar()}
 function goR(){if(st!=="i"||!IF)return;var f=IF,n=3;IF=null;state("cd",{});(function t(){if(!n)return f();var e=$("cd");if(e)e.innerHTML='<div class="st pop" style="font-size:110px;line-height:1">'+n+'</div>';wood([0,784,659,523][n],.3);n--;setTimeout(t,620)})()}
 function pickQ(d){var L=[];QB.forEach(function(q,i){if(q[0]===d&&!used[i])L.push(i)});if(!L.length){used={};return pickQ(d)}var i=L[R(L.length)];used[i]=1;try{localStorage.setItem("tv_used",JSON.stringify(used))}catch(e){}return QB[i]}
 var LT=["أ","ب","ج","د"],Q;
 function opts(o,y){return o.map(function(t,i){return'<div class="op gl c'+i+' pop" id="o'+i+'" style="animation-delay:'+(.15+i*.1)+'s;'+(i%2?"left":"right")+':60px;top:'+(y+(i>1?132:0))+'px;'+(t.length>22?"font-size:29px":"")+'"><u>'+LT[i]+'</u>'+t+'</div>'}).join("")}
 function ask(k){var q=pickQ(+k.charAt(1)),o=shuf(q.slice(2));Q={o:o,a:o.indexOf(q[2]),t:16};DUR=16000;T0=Date.now()+60000;var me=Q;PL.forEach(function(p){p.an=null;p.gn=0});state("q",{o:o,x2:bi});SN.sw();
  S.innerHTML=top(bi?"نقاط مضاعفة ×2":"سؤال وجواب")+'<div class="ab pan qx pop"'+(q[1].length>52?' style="font-size:39px"':"")+'>'+q[1]+'</div>'+opts(o,332)+'<div id="pl"></div>';bar();$("tm").textContent=Q.t;say(q[1],function(){if(Q===me&&!Q.dn&&st==="q")clock(Q.t,reveal)},8000)}
 var gu=[];
 function guess(){if(!gu.length)gu=shuf(GB);var g=gu.pop(),o=shuf([g[1]].concat(shuf(GB.filter(function(x){return x[1]!==g[1]})).slice(0,3).map(function(x){return x[1]})));Q={o:o,a:o.indexOf(g[1]),t:18,im:g};PL.forEach(function(p){p.an=null;p.gn=0});
  var im=new Image();im.onload=im.onerror=function(){state("g",{o:o});SN.sw();S.innerHTML=top("خمّن الأكلة")+'<div class="ab pan" style="left:60px;top:112px;width:560px;height:472px;overflow:hidden;background:#fff6dc"><img id="gi" src="'+im.src+'" style="position:absolute;left:5%;top:5%;width:90%;height:90%;object-fit:contain"></div>'+o.map(function(t,i){return'<div class="op gl c'+i+' pop" id="o'+i+'" style="right:60px;width:560px;height:102px;line-height:90px;top:'+(112+i*123)+'px;animation-delay:'+i*.1+'s"><u style="top:18px">'+LT[i]+'</u>'+t+'</div>'}).join("")+'<div id="pl"></div>';bar();
   clock(Q.t,reveal,function(f){var e=$("gi");if(e&&!Q.dn){var b=Math.max(0,46*Math.pow(1-f/.92,1.5)),v="blur("+b+"px) saturate("+(.5+.5*f)+")";e.style.webkitFilter=v;e.style.filter=v}})};im.src="../img/dish/"+g[0]+".webp"}
 function reveal(){clearInterval(tick);if(st!=="q"&&st!=="g")return;Q.dn=1;S.classList.remove("hot");var w=0;PL.forEach(function(p){if(p.an===Q.a){p.gn=Math.round((500+500*Math.max(0,Math.min(1,1-(p.at-T0)/DUR)))/10)*10*(bi?2:1);p.sc+=p.gn;w++}});
  var e=$("gi");if(e)e.style.webkitFilter=e.style.filter="none";
  Q.o.forEach(function(_,i){var d=$("o"+i);d.style.animation="none";d.className+=i===Q.a?" yes":" dim";var h=PL.filter(function(p){return p.an===i});if(h.length){d.style.opacity=1;d.innerHTML+='<div class="wh">'+h.map(function(p){return'<img src="'+avI(p.av)+'">'}).join("")+'</div>'}});
  state("r",{a:Q.a,g:gm()});bar();gain();w?SN.good():noise(500,140,.4,.4);var W=PL.filter(function(p){return p.gn}),A=Q.o[Q.a],t=!W.length?pk(["لم يعرفها أحد. الجواب: ","سؤال صعب! الجواب الصحيح: ","خدعكم هذا السؤال! الجواب: "])+A:W.length===1?pk(["أحسنت يا ","أنت بطل يا ","ممتاز يا "])+nm(W[0].av)+"!":W.length===2?"أحسنتما يا "+nm(W[0].av)+" ويا "+nm(W[1].av)+"!":W.length===PL.length?pk(["الجميع يعرفها! أنتم أبطال!","يا لكم من عائلة عبقرية!","ما شاء الله، كلكم أجبتم إجابة صحيحة!"]):pk(["رائع! الجواب: ","أحسنتم! الجواب: "])+A;
  after(2900,t,function(){(si+1)%4===0&&si<9?board():next()})}
 function gm(){var g={};PL.forEach(function(p){g[p.id]=p.gn||0});return g}
 function board(){var L=PL.slice().sort(function(a,b){return b.sc-a.sc}).slice(0,8),h=Math.min(78,520/L.length);state("b",{});SN.sw();S.innerHTML='<div class="ab st ce" style="left:0;right:0;top:20px;font-size:58px">الترتيب</div>'+L.map(function(p,i){return'<div class="ab pan pop" style="left:260px;right:260px;top:'+(124+i*h)+'px;height:'+(h-14)+'px;border-radius:24px;font-size:30px;line-height:'+(h-26)+'px;padding:0 90px 0 28px;animation-delay:'+(L.length-i)*.15+'s;'+(i?"":"background:#ffe27a")+'"><img class="av" src="'+avI(p.av)+'" style="position:absolute;right:12px;top:'+(-4)+'px;height:'+(h-14)+'px"><span>'+(i+1)+'. '+AN[p.av]+'</span><b style="float:left">'+p.sc+'</b></div>'}).join("");after(3300,L.length>1?nm(L[0].av)+" في الصدارة!":"",next)}
 /* ---- ارسم ---- */
 var WD=["بطة","قطة","جمل","سيارة","بيتزا","فيل","شجرة عليها عصفور","جدو مع نظارته","بيت الأحلام","سمكة قرش","رجل ثلج","إبريق شاي"],DR,wi=shuf(WD);
 function draw(){intro("جولة الرسم","جهّز إصبعك!","الجميع يرسم الشيء نفسه، ثم نصوّت للأجمل",function(){var w=wi.pop()||"بطة";PL.forEach(function(p){p.an=null;p.gn=0;p.dr=[]});DR=w;state("d",{w:w,t:45});var n=Math.max(PL.length,1),c=n<=3?n:n<=8?Math.ceil(n/2):Math.ceil(n/3),r=Math.ceil(n/c),W=Math.min(1180/c-26,(560/r-26)*4/3);
   S.innerHTML=top("ارسم: "+w)+'<div class="ab ce" id="dz" style="left:50%;width:'+(c*(W+30))+'px;margin-left:-'+(c*(W+30)/2)+'px;top:118px">'+PL.map(function(p){return dw(p,W)}).join("")+'</div>';say("ارسموا: "+w+". هيا!");var h=0;clock(45,vote,function(f){if(!h&&f>.77){h=1;say("بقيت عشر ثوانٍ!")}})})}
 function dw(p,W){return'<div class="dw" id="d_'+p.id+'"><canvas width="'+Math.round(W)+'" height="'+Math.round(W*.75)+'"></canvas><img class="av" src="'+avI(p.av)+'"><div class="vt"></div></div>'}
 function redraw(p){var d=$("d_"+p.id);if(!d)return;var c=d.firstChild;c.getContext("2d").clearRect(0,0,c.width,c.height);ink(c,p.dr||[])}
 function vote(){if(st!=="d")return;state("de",{});later(1200,function(){var L=PL.filter(function(p){return p.dr&&p.dr.length});if(L.length<2||PL.length<2){PL.forEach(function(p){p.gn=p.dr&&p.dr.length?300:0;p.sc+=p.gn});state("r",{a:-1,g:gm()});SN.clap();return after(3000,"رسمة جميلة!",next)}
   PL.forEach(function(p){p.an=null});state("v",{l:L.map(function(p){return[p.id,p.av]})});SN.sw();$("top").firstChild.textContent="صوّتوا من هواتفكم للأجمل!";PL.forEach(function(p){if(!p.dr||!p.dr.length){var e=$("d_"+p.id);e&&(e.style.opacity=.3)}});say("من الأجمل؟ صوّتوا الآن!");clock(20,voted)})}
 function voted(){clearInterval(tick);if(st!=="v")return;var c={},m=0;PL.forEach(function(p){if(p.an){c[p.an]=(c[p.an]||0)+1;m=Math.max(m,c[p.an])}});PL.forEach(function(p){p.gn=(p.dr&&p.dr.length?200:0)+(c[p.id]||0)*300;p.sc+=p.gn});SN.drum();state("vr",{});
  later(1100,function(){PL.forEach(function(p){var e=$("d_"+p.id);if(!e)return;if(c[p.id])e.lastChild.innerHTML='<span class="gl c2" style="border-radius:18px;padding:0 16px;border-width:3px;display:inline-block">'+c[p.id]+(c[p.id]===1?" صوت":" أصوات")+'</span>';if(m&&c[p.id]===m)e.className+=" win"});SN.clap();conf(40);state("r",{a:-1,g:gm()});var W=PL.filter(function(p){return m&&c[p.id]===m});after(3800,W.length===1?"الفائز في الرسم: "+nm(W[0].av)+"! أحسنت!":W.length?"تعادل! رسمات رائعة!":"رسمات جميلة!",board)})}
 function conf(n){for(var i=0;i<n;i++){var d=document.createElement("div");d.className="cf";d.style.cssText="left:"+R(1280)+"px;background:"+COL[1+R(5)]+";animation-duration:"+(2.2+Math.random()*2)+"s;animation-delay:"+Math.random()*1.2+"s";S.appendChild(d)}}
 function podium(){var L=PL.slice().sort(function(a,b){return b.sc-a.sc});state("end",{w:L.map(function(p){return p.id})});played++;SN.drum();
  S.innerHTML='<div class="ab st ce" style="left:0;right:0;top:14px;font-size:60px">أبطال السهرة!</div>';var X=[515,245,785],H=[330,262,206],C=["#ffb81c","#9fb2d6","#e08a4a"];
  [2,1,0].forEach(function(i,k){if(!L[i])return;setTimeout(function(){if(st!=="end")return;var d=document.createElement("div");d.className="pod pop";d.style.cssText="left:"+X[i]+"px;height:"+H[i]+"px;background:"+C[i];d.innerHTML='<img class="av" src="'+avI(L[i].av)+'">'+(i+1)+'<small>'+AN[L[i].av]+'</small><small style="margin-top:10px">'+L[i].sc+'</small>';S.appendChild(d);i?(wood(520,.3),say(["","المركز الثاني: ","المركز الثالث: "][i]+nm(L[i].av))):(SN.good(),SN.clap(),conf(80),setTimeout(function(){st==="end"&&say("وبطل السهرة: "+nm(L[0].av)+"! مبارك!")},700))},700+k*(canSay()?2300:1100))});
  setTimeout(function(){if(st==="end"){var d=document.createElement("div");d.className="ab ce";d.style.cssText="left:20px;width:215px;bottom:30px;font-size:25px;color:#fff;text-shadow:0 2px 0 #162048;line-height:1.5";d.innerHTML="تلعبون مرة أخرى؟ اضغطوا «من جديد» من الهاتف";S.appendChild(d)}},8500)}
 /* ---- رسائل الموبايلات ---- */
 function msg(m){var p=P(m.i);if(p)p.t=Date.now();
  if(m.k==="hi"){send();return}
  if(m.k==="j"){if(!AN[m.av])return;if(p){if(!PL.some(function(x){return x!==p&&x.av===m.av}))p.av=m.av}else{if(PL.length>=10||PL.some(function(x){return x.av===m.av})){send();return}PL.push({id:String(m.i).replace(/\W/g,""),av:m.av,sc:0,t:Date.now(),an:null,h:m.h?1:0,rd:0});if(m.h)AD=null;SN.join();st==="lobby"&&say("أهلًا "+nm(m.av)+"!")}cur.ad=adm();cur.pl=PL.map(function(x){return[x.id,x.av,x.sc]});send();st==="lobby"?lob():bar();return}
  if(!p)return;
  var A=p.id===adm();
  if(m.k==="rd"){if(st==="lobby"||st==="i"){if(m.v&&!p.rd)SN.lock();p.rd=m.v?1:0;bar();cur.rd=PL.filter(function(x){return x.rd}).length;send()}return}
  if(m.k==="go"){if(!A)return;hush();if(st==="lobby")start();else if(st==="i")goR();return}
  if(m.k==="again"){if(A&&st==="end")lobby();return}
  if(m.k==="vo"){if(A){VO=m.v?1:0;VO||hush();cur.vo=VO;send();VO&&say("الصوت يعمل")}return}
  if(m.k==="nx"){if(A&&(st==="r"||st==="b")&&TF){var f=TF;TF=null;PZ=0;clearTimeout(TM);hush();$("pz")&&$("pz").remove();f()}return}
  if(m.k==="ps"){if(A&&(st==="r"||st==="b")&&TF&&!PZ){PZ=1;clearTimeout(TM);cur.pz=1;send();var z=document.createElement("div");z.id="pz";z.className="ab pan ce pop";z.style.cssText="left:440px;width:400px;top:270px;padding:18px;font-size:44px;font-weight:800;z-index:9";z.textContent="استراحة ☕";S.appendChild(z)}return}
  if(m.s!==seq)return;
  if(m.k==="a"&&(st==="q"||st==="g")&&p.an==null&&m.v>=0&&m.v<4){p.an=m.v|0;p.at=Date.now();SN.lock();bar();if(allIn())later(350,reveal)}
  if(m.k==="v"&&st==="v"&&p.an==null&&m.v!==p.id&&P(m.v)){p.an=m.v;SN.lock();if(allIn())later(350,voted)}}
 function dmsg(m){var p=P(m.i);if(!p||!p.dr||(st!=="d"&&st!=="de"))return;p.t=Date.now();if(m.full)p.dr=m.full.slice(0,400);else if(m.l)p.dr=p.dr.concat(m.l).slice(0,400);if(m.l&&!m.full){var d=$("d_"+p.id);d&&ink(d.firstChild,m.l)}else redraw(p)}
 /* ---- الوصل: أول خادم بيرد ---- */
 function open(b){CODE=newCode(b);if(net)net.close();var done=0;net=new Net(CODE,"h",function(m){m.k==="dr"?dmsg(m):msg(m)},function(ok){$("net").style.display=ok||!done?"none":"block";if(ok){if(!done){done=1;clearTimeout(w);lobby()}else send()}});var w=setTimeout(function(){if(!done){net.close();open((b+1)%BK.length)}},5000)}
 document.addEventListener("keydown",function(e){if(e.keyCode===13||e.keyCode===32){ctx();if(st==="lobby")start();else if(st==="i")goR();else if(st==="end")lobby()}});document.addEventListener("click",function(){ctx()});
 S.innerHTML='<div class="ab st ce" style="left:0;right:0;top:300px;font-size:52px">نجهّز الغرفة…</div>';open(0);
 try{navigator.wakeLock&&navigator.wakeLock.request("screen")["catch"](function(){})}catch(e){}
 window.TVT={st:function(){return st},pl:PL,q:function(){return Q},skip:function(){DUR=1},code:function(){return CODE}};
})();
