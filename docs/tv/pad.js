/* الموبايل: يد اللاعب. بلا أسماء ولا بيانات، بس شخصية */
(function(){
 $("ph").style.display="flex";var ID,AV=null,C={s:-1,k:"",pl:[]},mine=null,B=$("bd"),net;
 try{ID=sessionStorage.getItem("tv_id")||"";AV=sessionStorage.getItem("tv_av_"+CODE)}catch(e){}if(!ID){ID="u"+rnd32().toString(36);try{sessionStorage.setItem("tv_id",ID)}catch(e){}}
 function tx(k,o){o=o||{};o.k=k;o.i=ID;o.s=C.s;net.pub("h",o)}
 function me(){for(var i=0;i<C.pl.length;i++)if(C.pl[i][0]===ID)return C.pl[i]}
 function buzz(n){try{navigator.vibrate&&navigator.vibrate(n)}catch(e){}}
 function txt(a,b){return'<div class="st t1">'+a+'</div>'+(b?'<div class="t2">'+b+'</div>':"")}
 function bar(){var m=me();$("bar").innerHTML=m?'<img class="av" src="'+avI(m[1])+'"><b>'+AN[m[1]]+'</b><span>'+m[2]+'</span>':'<b style="text-align:center">العب مع العائلة</b>'}
 function pick(){var t={};C.pl.forEach(function(p){if(p[0]!==ID)t[p[1]]=1});B.innerHTML=txt("اختر شخصيتك")+'<div class="gr">'+AVN.map(function(a){return'<button data-a="'+a[0]+'"'+(t[a[0]]?" disabled":"")+'><img src="'+avI(a[0])+'">'+a[1]+'</button>'}).join("")+'</div>';
  [].forEach.call(B.querySelectorAll("button"),function(b){b.onclick=function(){AV=b.getAttribute("data-a");try{sessionStorage.setItem("tv_av_"+CODE,AV)}catch(e){}buzz(20);tx("j",{av:AV});wake()}})}
 function wake(){try{navigator.wakeLock&&navigator.wakeLock.request("screen")["catch"](function(){})}catch(e){}}
 var vw="";
 function got(m){var ns=m.s!==C.s;C=m;bar();if(!me()){if(vw!=="pick"+C.pl.length){vw="pick"+C.pl.length;pick()}if(AV&&ns&&!C.pl.some(function(p){return p[1]===AV}))tx("j",{av:AV});return}
  if(vw.indexOf("pick")===0||ns){vw="g";show()}else if(C.k==="lobby")show()}
 function show(){var k=C.k;if(k!=="d"&&k!=="de")stop();
  if(k==="lobby"){B.innerHTML=txt("أنت جاهز! 🎉","عددكم الآن: "+C.pl.length+"<br>انتظر الباقي، ثم اضغط ابدأ")+'<button class="big gl">ابدأ اللعب</button>';B.querySelector("button").onclick=function(){buzz(30);tx("go")}}
  else if(k==="i")B.innerHTML=txt(C.b,"انظر إلى الشاشة الكبيرة 📺");
  else if(k==="q"||k==="g"){mine=null;B.innerHTML='<div class="an">'+C.o.map(function(t,i){return'<button class="gl c'+i+'">'+t+'</button>'}).join("")+'</div>';var A=B.firstChild;[].forEach.call(A.children,function(b,i){b.onclick=function(){if(mine!=null)return;mine=i;b.className+=" sel";A.className+=" dn";buzz(25);tx("a",{v:i});var s=C.s;setTimeout(function(){if(C.s===s)tx("a",{v:i})},900)}})}
  else if(k==="r"){var g=C.g&&C.g[ID]||0;B.innerHTML=C.a<0?txt("+"+g+" نقطة 🎨"):g?txt("صحيح! ✅","+"+g+" نقطة"):txt(mine==null?"انتهى الوقت ⏰":"ليست هذه! ❌","الجولة القادمة لك 💪");buzz(g?[30,40,60]:120)}
  else if(k==="d")draw();
  else if(k==="de"){full();stop();B.innerHTML=txt("انتهى الوقت! 🎨","لنرَ ماذا رسمتم")}
  else if(k==="v"){mine=null;B.innerHTML=txt("من الأجمل؟","انظر إلى الشاشة وصوّت")+'<div class="gr">'+C.l.map(function(p){return'<button data-a="'+p[0]+'"'+(p[0]===ID?" disabled":"")+'><img src="'+avI(p[1])+'">'+(p[0]===ID?"رسمتك":AN[p[1]])+'</button>'}).join("")+'</div>';[].forEach.call(B.querySelectorAll("button"),function(b){b.onclick=function(){if(mine)return;mine=b.getAttribute("data-a");buzz(25);tx("v",{v:mine});B.innerHTML=txt("وصل صوتك! 🗳️","ننتظر الباقي")}})}
  else if(k==="vr"||k==="b"){var s=C.pl.slice().sort(function(a,b){return b[2]-a[2]}),n=0;s.forEach(function(p,i){if(p[0]===ID)n=i+1});B.innerHTML=k==="b"?txt("ترتيبك: "+n,n===1?"أنت في الصدارة! 👑":"الأول قريب منك 😏"):txt("نعدّ الأصوات… 🥁")}
  else if(k==="end"){var w=C.w.indexOf(ID)+1;B.innerHTML=txt(w===1?"أنت البطل! 🏆":w<4?"أحسنت! المركز "+w+" 🎉":"المركز "+w+" 💪","سهرة جميلة!")+'<button class="big gl">من جديد 🔄</button><a class="t2" style="margin-top:22px" href="../app" target="_blank">حمّل «ألغاز توبس» والعب كل يوم</a>';B.querySelector("button").onclick=function(){buzz(30);tx("again")}}}
 /* ---- الرسم ---- */
 var L=[],Pd=[],pt=0,col=0,wd=7,iv,dt;
 function stop(){clearInterval(iv);clearInterval(dt);iv=dt=0}
 function flush(){if(Pd.length){net.pub("h",{k:"dr",i:ID,l:Pd});Pd=[]}}
 function full(){if(iv||L.length)net.pub("h",{k:"dr",i:ID,full:L.slice(-400)})}
 function draw(){stop();L=[];Pd=[];col=0;B.innerHTML='<div class="t2" style="margin:4px 0;font-size:25px">ارسم: <b style="color:#ffe066">'+C.w+'</b> <span id="dt"></span></div><div id="cvw"><canvas id="cv"></canvas></div><div class="pt">'+COL.map(function(c,i){return'<button data-c="'+i+'" style="background:'+c+'"'+(i?"":' class="on"')+'>'+(i===7?"🧽":"")+'</button>'}).join("")+'<button data-w="1">✏️</button><button data-x="1">🗑️</button></div>';
  var c=$("cv"),w=$("cvw"),W=Math.min(w.clientWidth-4,(w.clientHeight-8)*4/3),d=Math.min(2,window.devicePixelRatio||1);c.width=W*d;c.height=W*.75*d;c.style.width=W+"px";c.style.height=W*.75+"px";var left=C.t;dt=setInterval(function(){left--;var e=$("dt");if(e)e.textContent=left>0?"⏱️ "+left:""},1000);
  function xy(e){var r=c.getBoundingClientRect();return[Math.max(0,Math.min(400,Math.round((e.clientX-r.left-4)/(r.width-8)*400))),Math.max(0,Math.min(300,Math.round((e.clientY-r.top-4)/(r.height-8)*300)))]}
  var a=null;c.onpointerdown=function(e){e.preventDefault();try{c.setPointerCapture(e.pointerId)}catch(x){}var p=xy(e);a=[col,col===7?26:wd,p[0],p[1]];ink(c,[a])};
  c.onpointermove=function(e){if(!a)return;e.preventDefault();var p=xy(e),n=a.length,x=a[n-2],y=a[n-1];if(Math.abs(p[0]-x)+Math.abs(p[1]-y)<4)return;a.push(p[0],p[1]);ink(c,[[a[0],a[1],x,y,p[0],p[1]]]);if(a.length>62){L.push(a);Pd.push(a);a=[a[0],a[1],p[0],p[1]]}};
  c.onpointerup=c.onpointercancel=function(){if(a){L.push(a);Pd.push(a);a=null}};
  [].forEach.call(B.querySelectorAll(".pt button"),function(b){b.onclick=function(){if(b.getAttribute("data-x")){L=[];Pd=[];c.getContext("2d").clearRect(0,0,c.width,c.height);net.pub("h",{k:"dr",i:ID,full:[]});return}if(b.getAttribute("data-w")){wd=wd===7?16:7;b.textContent=wd===7?"✏️":"🖌️";return}col=+b.getAttribute("data-c");[].forEach.call(B.querySelectorAll("[data-c]"),function(x){x.className=x===b?"on":""})}});iv=setInterval(flush,350)}
 bar();B.innerHTML=txt("لحظة…","نتصل بالشاشة");
 net=new Net(CODE,"p",got,function(ok){$("net").style.display=ok?"none":"block";if(ok)net.pub("h",{k:"hi",i:ID})});setTimeout(function(){if(C.s<0)B.innerHTML=txt("لا نجد الشاشة","تأكد أن الصفحة ما زالت مفتوحة على التلفزيون، ثم امسح المربع من جديد")},12000);
 setInterval(function(){if(net.ok)net.pub("h",{k:"hb",i:ID})},4000);
 document.addEventListener("visibilitychange",function(){if(!document.hidden){net.kick();if(net.ok)net.pub("h",{k:"hi",i:ID});wake()}});
})();
