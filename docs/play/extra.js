/* ======================================================================
   ألعاب سريعة 🎮 + تمرين العقل 🧠 + مصروف البيت 💰
   ملف مستقل يُحمَّل بعد السكربت الرئيسي.
   ====================================================================== */
(function(){
const S=document.createElement("div");
S.innerHTML=`
<section id="arcade" class="screen">
  <div class="ghead"><div class="xbtn" onclick="tap();go('home')">→</div><div class="big stroke" style="font-size:30px;flex:1">${tL("🎮 ألعاب سريعة")}</div></div>
  <div class="brainc card" onclick="brainStart()"><div class="bi">🧠</div><div style="flex:1">${tL("<b>تمرين العقل اليومي</b>")}<small id="brSub">${tL("4 ألعاب قصيرة… واعرف عمر عقلك!</small>")}</div><span class="bgo">${tL("ابدأ ◀")}</span></div>
  <div class="brh card" id="brHist"></div>
  <div class="agrid" id="agrid"></div>
</section>
<section id="ag" class="screen agscr">
  <div class="ghead"><div class="xbtn" onclick="agQuit()">✕</div><div class="big stroke" id="agT" style="font-size:24px;flex:1"></div><div class="agsc">${tL("<small>النقاط</small>")}<b id="agS">0</b></div></div>
  <div class="agtb"><i id="agTB"></i></div>
  <div class="agA" id="agA"></div>
</section>
<section id="money" class="screen mscr">
  <div class="ghead"><div class="xbtn" onclick="tap();go('home')">→</div><div class="big stroke" style="font-size:28px;flex:1">${tL("💰 مصروف البيت")}</div><button class="kheart" onclick="mSettings()">⚙️</button></div>
  <div id="mBody" class="mbody"></div>
  <button class="madd" onclick="mAdd()">${tL("＋ مصروف")}</button>
</section>`;
document.addEventListener("DOMContentLoaded",()=>{},{once:true});
const host=document.querySelector(".screen").parentNode;[...S.children].forEach(c=>host.appendChild(c));
const _go=window.go;window.go=function(id){_go(id);if(id==="arcade")drawArcade();if(id==="money"){if(!mMon)mMon=mNowKey();mDraw()}};
document.querySelectorAll("#arcade,#ag,#money").forEach(sc=>{const h=sc.querySelector(":scope > .ghead");if(h)sc.addEventListener("scroll",()=>h.classList.toggle("stuck",sc.scrollTop>6),{passive:true})});
})();

/* ---------- أدوات ---------- */
const xrnd=n=>Math.floor(Math.random()*n),xpick=a=>a[xrnd(a.length)],xshuf=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=xrnd(i+1);[a[i],a[j]]=[a[j],a[i]]}return a};
const boo=()=>{beep(220,.18,"square")};
function agP(){const p=players[cur];p.arc=p.arc||{};p.brain=p.brain||{};return p}

/* ---------- قائمة الألعاب ---------- */
const GAMES={
 balloon:{n:tL("فقّع البالونات"),e:"🎈",d:tL("كل بالون فيه مفاجأة… عملة؟ جوهرة؟ ولا بيضة؟! 🥚"),c:"#ff8fbf,#f0568f",t:40},
 memory:{n:tL("ذاكرة العيلة"),e:"🃏",d:tL("اقلب الكروت ولاقي الأزواج"),c:"#9b6dff,#6a3fd8",t:60},
 odd:{n:tL("أوجد المختلف"),e:"🔍",d:tL("إيموجي واحد مختلف… لاقيه بسرعة!"),c:"#4fb0ff,#1f8fef",t:40},
 match:{n:tL("وصّل الصح"),e:"🔗",d:tL("كل شي مع شريكه"),c:"#6fd16a,#3aa83a",t:60},
 math:{n:tL("صيد الجواب"),e:"➕",d:tL("حساب سريع… فقّع الجواب الصح"),c:"#ffb347,#f26b1d",t:45},
 cups:{n:tL("لعبة الكاسات"),e:"🥤",i:"icon_cups.webp",d:tL("العملة تحت أي كاسة؟ ركّز!"),c:"#ff6a6a,#d8263a",t:120},
 sticks:{n:tL("عيدان الكبريت"),e:"🔥",i:"icon_sticks.webp",d:tL("حرّك عودًا واحدًا لتصير المعادلة صح"),c:"#8d6e63,#5d4037",t:120}};
function drawArcade(){const p=agP();
 $("agrid").innerHTML=Object.entries(GAMES).map(([k,g])=>`<div class="agc" style="background:linear-gradient(135deg,${g.c})" onclick="agStart('${k}')"><span class="agi">${g.i?`<img src="${IMGP}${g.i}" alt="">`:g.e}</span><b>${g.n}</b><small>${g.d}</small><i>🏆 ${AR(p.arc[k]||0)}</i></div>`).join("");
 const today=p.brain[dayN()];$("brSub").textContent=today?`${tL("عمر عقلك اليوم: {0} سنة 😎 العب مرة ثانية للتحسين",AR(today))}`:tL("4 ألعاب قصيرة… واعرف عمر عقلك! (+30 🪙)");
 const days=[...Array(7)].map((_,i)=>dayN()-6+i),vals=days.map(d=>p.brain[d]||0);
 $("brHist").style.display=vals.some(v=>v)?"":"none";
 $("brHist").innerHTML=`${tL("<b>📈 عمر عقلك آخر 7 أيام</b>")}<div class="brb">${days.map((d,i)=>`<div><i style="height:${vals[i]?Math.max(12,100-(vals[i]-18)*1.6):0}%">${vals[i]?AR(vals[i]):""}</i><small>${i===6?tL("اليوم"):[tL("أحد"),tL("اثنين"),tL("ثلاثاء"),tL("أربعاء"),tL("خميس"),tL("جمعة"),tL("سبت")][new Date(Date.now()-(6-i)*864e5).getDay()]}</small></div>`).join("")}</div><small class="brn">${tL("كل ما قلّ الرقم، كان عقلك أنشط 💪</small>")}`}

/* ---------- محرّك اللعب ---------- */
let AG=null;
function agStart(k,opt){tap();opt=opt||{};const g=GAMES[k];if(opt.brain&&window.tlPeek){tlLast=0;setTimeout(()=>tlPeek("idea",`${tL("يلا! {0} {1}",g.e,g.n)}`,1900),150)}AG={k,sc:0,t:opt.t||g.t,left:opt.t||g.t,brain:opt.brain,end:0,timers:[],raf:0,stop:false};
 go("ag");$("agT").textContent=g.e+" "+g.n;$("agS").textContent="0";$("agA").innerHTML="";$("agA").className="agA ag-"+k;$("agA").style.background="";
 const startPlay=()=>{AG.end=Date.now()+AG.t*1000;agTick();GPLAY[k]($("agA"))};
 agCount(startPlay)}
function agCount(fn){const a=$("agA");let n=3;a.innerHTML=`<div class="agcd">3</div>`;const iv=setInterval(()=>{n--;if(!AG||AG.stop){clearInterval(iv);return}
 if(n>0){a.querySelector(".agcd").textContent=AR(n);tap()}else{clearInterval(iv);a.innerHTML="";yay();fn()}},650);tap()}
function agTick(){if(!AG||AG.stop)return;const left=Math.max(0,AG.end-Date.now());if(!AG.pk10&&left<10000&&left>2000&&AG.t>=40&&window.tlPeek){AG.pk10=1;tlPeek("hurry",tlPick([tL("بسرعة! ⏰ آخر 10 ثواني"),tL("يلا يلا! ⏳")]),1800)}AG.left=left/1000;$("agTB").style.width=(left/(AG.t*1000)*100)+"%";$("agTB").classList.toggle("low",left<8000);
 if(left<=0){agEnd();return}AG.raf=requestAnimationFrame(agTick)}
function agAdd(n){if(!AG||AG.stop)return;AG.sc=Math.max(0,Math.round(AG.sc+n));$("agS").textContent=AR(AG.sc);const s=$("agS");s.classList.remove("pop");void s.offsetWidth;s.classList.add("pop")}
function agFx(x,y,txt,cl){const a=$("agA"),f=document.createElement("div");f.className="agfx "+(cl||"");f.textContent=txt;f.style.left=x+"px";f.style.top=y+"px";a.appendChild(f);setTimeout(()=>f.remove(),800)}
function agClear(){if(!AG)return;AG.stop=true;cancelAnimationFrame(AG.raf);cancelAnimationFrame(AG.raf2);AG.timers.forEach(t=>{clearInterval(t);clearTimeout(t)})}
function agQuit(){tap();if(!AG){go("arcade");return}
 if(AG.brain){modal(`<h2>${tL("نوقف التمرين؟")}</h2><p style="font-weight:600;color:#6a7395">${tL("رح يضيع تقدّم تمرين اليوم.")}</p><div style="display:flex;gap:8px;margin-top:12px"><button class="btn white" style="flex:1" onclick="tap();closeM()">${tL("كمّل")}</button><button class="btn pink" style="flex:1" onclick="closeM();agClear();BR=null;AG=null;go('arcade')">${tL("وقّف")}</button></div>`);return}
 agClear();AG=null;go("arcade")}
function agEnd(){const g=AG;agClear();window.tlHide&&tlHide();if(g.brain){brainNext(g.sc);return}
 const p=agP(),best=p.arc[g.k]||0,nb=g.sc>best;if(nb&&g.sc>0)window.TWIN=1;if(nb)p.arc[g.k]=g.sc;const coins=Math.min(25,Math.floor(g.sc/4));p.coins+=coins;persist();refreshCoins();
 if(nb&&g.sc>0){yay();confetti()}else tap();
 modal(`<div style="font-size:54px">${g.sc>=best&&g.sc>0?"🏆":"⏰"}</div><h2>${nb&&g.sc>0?tL("رقم قياسي جديد!"):tL("انتهى الوقت!")}</h2>
 <div class="agres"><div>${tL("<small>نقاطك</small><b>{0}</b>",AR(g.sc))}</div><div>${tL("<small>أفضل نتيجة</small><b>{0}</b>",AR(Math.max(best,g.sc)))}</div><div>${tL("<small>ربحت</small><b>+{0} 🪙</b>",AR(coins))}</div></div>
 <div class="agbtns"><button class="btn white" onclick="closeM();AG=null;go('arcade')">${tL("رجوع")}</button><button class="btn green" onclick="closeM();agStart('${g.k}')">${tL("🔄 مرة ثانية")}</button></div>`);
 if(g.sc>0)setTimeout(()=>{try{addPts(Math.min(15,Math.ceil(g.sc/5)))}catch(e){}},400);AG=null}

const GPLAY={};
/* ===== 1) البالونات ===== */
GPLAY.balloon=function(A){const p=players[cur];let dbl=0;
 A.innerHTML=`<div class="bme"><div class="bmeav">${pav(p.av,p.fr)}<span class="splat"></span></div></div><div class="bx2">${tL("⭐ نقاط مضاعفة!")}</div>`;
 const W=()=>A.clientWidth,H=()=>A.clientHeight,list=[];
 const TYPES=[["🪙",62,1,"#ffd23c"],["💎",8,5,"#7fd8ff"],["⭐",7,0,"#ffe066"],["🥚",17,-5,"#ffffff"],["🍬",6,3,"#ff9fd0"]];
 const spawn=()=>{if((!AG||AG.stop))return;let r=xrnd(100),t=TYPES[0];for(const x of TYPES){if(r<x[1]){t=x;break}r-=x[1]}
  const b=document.createElement("div"),sz=58+xrnd(18),col=xpick(["#ff5a6e","#ffb02e","#4fb0ff","#6fd16a","#b26dff","#ff7ac0"]);
  b.className="bal";b.style.cssText=`width:${sz}px;height:${sz*1.2}px;--c:${col}`;b.innerHTML="";
  const o={el:b,x:10+xrnd(Math.max(10,W()-sz-20)),y:H()+20,v:(70+xrnd(60)+Math.min(80,(AG.t-AG.left)*2.2)),w:xrnd(628)/100,t};
  b.style.transform=`translate(${o.x}px,${o.y}px)`;
  b.addEventListener("pointerdown",ev=>{ev.preventDefault();if(o.dead)return;o.dead=1;pop(o)});A.appendChild(b);list.push(o)};
 const pop=o=>{const b=o.el,[em,,val]=o.t,cx=o.x+b.offsetWidth/2,cy=o.y;b.innerHTML=`<span>${em}</span>`;b.classList.add("pp");setTimeout(()=>b.remove(),260);agFx(cx-14,cy-30,em,"em");
  if(em==="⭐"){dbl=Date.now()+5000;A.querySelector(".bx2").classList.add("on");setTimeout(()=>A.querySelector(".bx2")&&A.querySelector(".bx2").classList.remove("on"),5000);beep(990,.12,"sine");agFx(cx,cy,"×2","gold");return}
  if(em==="🥚"){boo();agAdd(val);agFx(cx,cy,AR(val),"bad");egg(cx,cy);return}
  const v=val*(Date.now()<dbl?2:1);agAdd(v);beep(500+v*60,.07);agFx(cx,cy,"+"+AR(v),"good")};
 const egg=(x,y)=>{const e=document.createElement("div");e.className="eggfly";e.textContent="🥚";e.style.left=x+"px";e.style.top=y+"px";A.appendChild(e);
  const av=A.querySelector(".bmeav"),r=av.getBoundingClientRect(),ra=A.getBoundingClientRect();
  requestAnimationFrame(()=>{e.style.left=(r.left-ra.left+r.width/2-18)+"px";e.style.top=(r.top-ra.top+r.height/3)+"px";e.style.transform="rotate(540deg) scale(1.3)"});
  setTimeout(()=>{e.remove();av.classList.remove("hit");void av.offsetWidth;av.classList.add("hit");beep(160,.25,"sawtooth")},450)};
 let last=performance.now();const loop=now=>{if((!AG||AG.stop))return;const dt=Math.min(.05,(now-last)/1000);last=now;
  for(let i=list.length-1;i>=0;i--){const o=list[i];o.y-=o.v*dt;o.w+=dt*2;const x=o.x+Math.sin(o.w)*10;o.el.style.transform=`translate(${x}px,${o.y}px)`;if(o.y<-120){o.el.remove();list.splice(i,1)}}
  AG.raf2=requestAnimationFrame(loop)};AG.raf2=requestAnimationFrame(loop);
 spawn();AG.timers.push(setInterval(()=>{spawn();if(AG.t-AG.left>15&&xrnd(2))spawn()},620));
 };

/* ===== 2) ذاكرة العيلة ===== */
const MEM_FACES=["tops","jiddo","teta","mom","dad","sami","lulu","uncle","ziad","neighbor","abu","delivery"];
GPLAY.memory=function(A){let lvl=0;const sizes=[3,4,6,8];
 const round=()=>{const n=sizes[Math.min(lvl,sizes.length-1)],faces=xshuf(MEM_FACES).slice(0,n),cards=xshuf([...faces,...faces]);let open=[],done=0,lock=false;
  const cols=n<=3?3:n<=4?4:4;A.innerHTML=`<div class="mlvl">${tL("مرحلة {0} • {1} أزواج",AR(lvl+1),AR(n))}</div><div class="mgrid" style="grid-template-columns:repeat(${cols},1fr)">${cards.map((f,i)=>`<div class="mc" data-f="${f}" data-i="${i}"><div class="mi"><div class="mf mb">?</div><div class="mf mfr"><img src="${IMGP}p_${f}.webp" alt=""></div></div></div>`).join("")}</div>`;
  A.querySelectorAll(".mc").forEach(c=>c.addEventListener("pointerdown",()=>{if(lock||(!AG||AG.stop)||c.classList.contains("op"))return;c.classList.add("op");tap();open.push(c);
   if(open.length===2){lock=true;const [a,b]=open;if(a.dataset.f===b.dataset.f){setTimeout(()=>{a.classList.add("ok");b.classList.add("ok");beep(880,.1,"sine");agAdd(10);open=[];lock=false;done++;
     if(done===n){yay();agAdd(15+lvl*5);lvl++;setTimeout(()=>{if(!(!AG||AG.stop))round()},600)}},250)}
    else setTimeout(()=>{a.classList.remove("op");b.classList.remove("op");open=[];lock=false},700)}}))};
 round()};

/* ===== 3) أوجد المختلف ===== */
const ODD=[["🍎","🍏"],["🐶","🐱"],["⚽","🏀"],["🌞","🌝"],["🚗","🚕"],["😀","😃"],["😁","😄"],["🙂","😊"],["😐","😑"],["😗","😙"],["🌕","🌖"],["⏰","⌚"],["🐻","🐨"],["💛","🧡"],["🔵","🟣"],["😺","😸"]];
GPLAY.odd=function(A){let found=0;
 const round=()=>{const n=Math.min(7,3+Math.floor(found/2)),pair=ODD[Math.min(ODD.length-1,xrnd(4)+Math.floor(found/2))],sw=xrnd(2),base=pair[sw],odd=pair[1-sw],k=xrnd(n*n);
  A.innerHTML=`<div class="ogrid" style="grid-template-columns:repeat(${n},1fr);font-size:${Math.floor(230/n)}px">${[...Array(n*n)].map((_,i)=>`<span data-o="${i===k?1:0}">${i===k?odd:base}</span>`).join("")}</div>`;
  A.querySelectorAll(".ogrid span").forEach(s=>s.addEventListener("pointerdown",e=>{if((!AG||AG.stop))return;const r=s.getBoundingClientRect(),ra=A.getBoundingClientRect();
   if(s.dataset.o==="1"){found++;agAdd(1+Math.floor(found/4));beep(880,.08,"sine");s.classList.add("hit");setTimeout(()=>{if(!(!AG||AG.stop))round()},220)}
   else{boo();s.classList.add("no");AG.end-=2000;agFx(r.left-ra.left,r.top-ra.top,tL("-2 ث"),"bad")}}))};
 round()};

/* ===== 4) وصّل الصح ===== */
const MATCH=[
 [tL("الحيوانات وأكلها"),[["🐒","🍌"],["🐰","🥕"],["🐼","🎋"],["🐭","🧀"],["🐶","🦴"],["🐝","🌸"],["🐱","🐟"],["🐄","🌾"]]],
 [tL("المهن وأدواتها"),[["👨‍🍳","🍳"],["👨‍🚒","🚒"],["👨‍⚕️","💉"],["👨‍🌾","🚜"],["👨‍🏫","📚"],["👮","🚓"],["👨‍✈️","✈️"],["👨‍🔧","🔧"]]],
 [tL("الأعلام والبلاد"),[["🇸🇦",tL("السعودية")],["🇪🇬",tL("مصر")],["🇲🇦",tL("المغرب")],["🇯🇴",tL("الأردن")],["🇱🇧",tL("لبنان")],["🇹🇳",tL("تونس")],["🇩🇿",tL("الجزائر")],["🇦🇪",tL("الإمارات")],["🇵🇸",tL("فلسطين")],["🇮🇶",tL("العراق")],["🇯🇵",tL("اليابان")],["🇧🇷",tL("البرازيل")],["🇮🇹",tL("إيطاليا")],["🇹🇷",tL("تركيا")]]],
 [tL("الأشياء وأماكنها"),[["🛏️",tL("غرفة النوم")],["🍳",tL("المطبخ")],["🚿",tL("الحمّام")],["📺",tL("الصالون")],["🚗",tL("الكراج")],["🌳",tL("الحديقة")],["📚",tL("المكتبة")],["⚽",tL("الملعب")]]]];
GPLAY.match=function(A){let r0=0;
 const round=()=>{const [tt,pairs]=MATCH[r0%MATCH.length],ps=xshuf(pairs).slice(0,5),L=ps.map((x,i)=>({v:x[0],i})),R=xshuf(ps.map((x,i)=>({v:x[1],i})));let sel=null,done=0;
  A.innerHTML=`<div class="mlvl">${tt}</div><div class="mtc"><svg class="mtl"></svg><div class="mcol">${L.map(x=>`<button class="mt" data-s="L" data-i="${x.i}">${x.v}</button>`).join("")}</div><div class="mcol">${R.map(x=>`<button class="mt ${x.v.length>2?"txt":""}" data-s="R" data-i="${x.i}">${x.v}</button>`).join("")}</div></div>`;
  const svg=A.querySelector(".mtl"),box=A.querySelector(".mtc");
  const line=(a,b,cl)=>{const ra=box.getBoundingClientRect(),p=a.getBoundingClientRect(),q=b.getBoundingClientRect();
   const x1=(p.left<q.left?p.right:p.left)-ra.left,x2=(p.left<q.left?q.left:q.right)-ra.left,y1=p.top+p.height/2-ra.top,y2=q.top+q.height/2-ra.top;
   svg.insertAdjacentHTML("beforeend",`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" class="${cl}"/>`)};
  A.querySelectorAll(".mt").forEach(b=>b.addEventListener("pointerdown",()=>{if((!AG||AG.stop)||b.classList.contains("ok"))return;tap();
   if(!sel||sel.dataset.s===b.dataset.s){if(sel)sel.classList.remove("sel");sel=b;b.classList.add("sel");return}
   if(sel.dataset.i===b.dataset.i){sel.classList.remove("sel");sel.classList.add("ok");b.classList.add("ok");line(sel,b,"good");beep(880,.08,"sine");agAdd(2);done++;sel=null;
    if(done===5){yay();agAdd(3);r0++;setTimeout(()=>{if(!(!AG||AG.stop))round()},700)}}
   else{boo();b.classList.add("no");sel.classList.add("no");const a=sel;setTimeout(()=>{a.classList.remove("no","sel");b.classList.remove("no")},450);sel=null;AG.end-=2000}}))};
 round()};

/* ===== 5) صيد الجواب ===== */
GPLAY.math=function(A){let n=0,streak=0;
 const q=()=>{const lv=Math.floor(n/4);let a,b,op,r;
  if(lv===0){a=1+xrnd(9);b=1+xrnd(9);op="+";r=a+b}
  else if(lv===1){a=5+xrnd(15);b=1+xrnd(a-1);op=xrnd(2)?"+":"−";r=op==="+"?a+b:a-b}
  else if(lv===2){a=2+xrnd(8);b=2+xrnd(8);op="×";r=a*b}
  else{const t=xrnd(3);if(t===0){a=10+xrnd(40);b=10+xrnd(40);op="+";r=a+b}else if(t===1){b=2+xrnd(8);r=2+xrnd(9);a=b*r;op="÷"}else{a=3+xrnd(10);b=3+xrnd(10);op="×";r=a*b}}
  const opts=new Set([r]);while(opts.size<4){const d=r+(xrnd(2)?1:-1)*(1+xrnd(Math.max(3,Math.round(r*.3))));if(d>=0)opts.add(d)}
  A.innerHTML=`<div class="mq"><bdi dir="ltr">${AR(a)} ${op} ${AR(b)} = ؟</bdi></div><div class="mopts">${xshuf([...opts]).map((v,i)=>`<button class="mo" style="--d:${i*.15}s" data-v="${v}">${AR(v)}</button>`).join("")}</div><div class="mstreak">${streak>=3?"🔥 ".repeat(Math.min(5,streak-2)):""}</div>`;
  A.querySelectorAll(".mo").forEach(btn=>btn.addEventListener("pointerdown",()=>{if((!AG||AG.stop))return;
   if(+btn.dataset.v===r){n++;streak++;const g=1+(streak>=5?1:0)+Math.floor(lv/2);agAdd(g);beep(700+streak*40,.08,"sine");btn.classList.add("hit");setTimeout(()=>{if(!(!AG||AG.stop))q()},180)}
   else{streak=0;boo();btn.classList.add("no");AG.end-=1500}}))};
 q()};

/* ---------- تمرين العقل ---------- */
let BR=null;
const BR_SEQ=[["odd",25,8],["math",25,10],["memory",35,40],["match",30,12]];
function brainStart(){tap();BR={i:-1,perf:[]};modal(`<div style="font-size:56px">🧠</div><h2>${tL("تمرين العقل اليومي")}</h2><p style="font-weight:600;color:#6a7395;margin:6px 0 10px">${tL("4 ألعاب قصيرة ورا بعض:<br>🔍 تركيز • ➕ حساب • 🃏 ذاكرة • 🔗 منطق<br>وبالآخر بنقلك قديش عمر عقلك اليوم!")}</p><button class="btn green" style="width:100%" onclick="closeM();brainNext()">${tL("يلّا نبدأ!")}</button>`)}
function brainNext(sc){if(!BR)return;if(sc!=null){const cur0=BR_SEQ[BR.i];BR.perf.push(Math.min(1.4,sc/cur0[2]))}
 BR.i++;if(BR.i>=BR_SEQ.length){brainDone();return}
 const [k,t]=BR_SEQ[BR.i];modal(`<div class="brstep">${BR_SEQ.map((x,i)=>`<i class="${i<BR.i?"d":i===BR.i?"n":""}">${GAMES[x[0]].e}</i>`).join("")}</div><h2>${AR(BR.i+1)}/4: ${GAMES[k].n}</h2><p style="font-weight:600;color:#6a7395;margin:6px 0 12px">${tL("{0} • {1} ثانية",GAMES[k].d,AR(t))}</p><button class="btn green" style="width:100%" onclick="closeM();agStart('${k}',{t:${t},brain:1})">${tL("جاهز ◀")}</button>`)}
function brainDone(){const p=agP(),avg=BR.perf.reduce((a,b)=>a+b,0)/BR.perf.length,age=Math.max(18,Math.min(75,Math.round(72-46*Math.min(avg,1.25)/1.25)));
 const first=!p.brain[dayN()];const prev=p.brain[dayN()];p.brain[dayN()]=prev?Math.min(prev,age):age;if(first){p.coins+=30}persist();refreshCoins();yay();confetti();
 const ks=Object.keys(p.brain).map(Number).sort((a,b)=>a-b);if(ks.length>40)ks.slice(0,ks.length-40).forEach(k=>delete p.brain[k]);persist();
 const msg=age<=25?tL("عقل خارق! 🚀"):age<=35?tL("عقل نشيط جدًا 💪"):age<=50?tL("منيح! كل يوم تمرين وبتشوف الفرق 🙂"):tL("العقل متل العضلة… تمرّن كل يوم 😉");
 modal(`<div style="font-size:50px">🧠</div><h2>${tL("عمر عقلك اليوم")}</h2><div class="bage">${tL("{0}<small>سنة</small>",AR(age))}</div><p style="font-weight:800;margin:4px 0">${msg}</p>
 <div class="brperf">${BR_SEQ.map((x,i)=>`<div><span>${GAMES[x[0]].e}</span><i><b style="width:${Math.round(Math.min(1,BR.perf[i]/1.25)*100)}%"></b></i></div>`).join("")}</div>
 ${first?`<p style="font-weight:800;color:#e8a000">${tL("+30 🪙 مكافأة تمرين اليوم")}</p>`:""}
 <div class="agbtns"><button class="btn blue" onclick="brainShare(${age})">${tL("📤 تحدّاهم")}</button><button class="btn white" onclick="closeM();go('arcade')">${tL("تمام")}</button></div>`);
 BR=null;AG=null}
function brainShare(age){closeM();shareText(`${tL("🧠 عمر عقلي اليوم {0} سنة بتمرين العقل في «ألغاز توبس»!\nقدّك تطلع أصغر مني؟ 😏",AR(age))}`)}

/* ======================================================================
   💰 مصروف البيت — للعيلة كلها (مش لكل لاعب)، محفوظ عالموبايل فقط
   ====================================================================== */
const MKEY="tops_money";
const MCATS=[["food","🛒",tL("أكل ومشتريات"),"#4caf50"],["bills","💡",tL("فواتير"),"#ffb300"],["trans","🚗",tL("مواصلات"),"#2f8cf0"],["school","🏫",tL("مدارس"),"#9b6dff"],["health","💊",tL("صحة"),"#e8263a"],["home","🏠",tL("بيت"),"#795548"],["fun","🎉",tL("طلعات"),"#ff7ac0"],["other","🎁",tL("غيرو"),"#90a4ae"]];
const MCUR=["ل.س","$","€","₺","ر.س","د.إ","د.أ","ج.م","د.م","د.ع","د.ك","ر.ق"];
let M=null,mMon=0,mOpen=false;
function mLoad(){try{M=JSON.parse(localStorage.getItem(MKEY))}catch(e){}M=M||{cur:{ar:"ل.س",en:"$",de:"€"}[LANG]||"$",budget:0,pin:null,items:[],dig:"en"};if(!M.dig)M.dig="en";return M}
function mSave(){try{localStorage.setItem(MKEY,JSON.stringify(M))}catch(e){}}
const mAR=x=>M&&M.dig==="ar"?ARd(x):String(x);
function mFmt(n){const s=Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g,M&&M.dig==="ar"?"٬":LANG==="de"?".":",");return mAR(s)}
function mMoney(n){return`<bdi>${mFmt(n)} ${tL(M.cur)}</bdi>`}
const mKey=(d)=>{const x=new Date(d);return x.getFullYear()*12+x.getMonth()};
const mNowKey=()=>mKey(Date.now());
const MONTHS=[tL("كانون الثاني"),tL("شباط"),tL("آذار"),tL("نيسان"),tL("أيار"),tL("حزيران"),tL("تموز"),tL("آب"),tL("أيلول"),tL("تشرين الأول"),tL("تشرين الثاني"),tL("كانون الأول")];
const mName=k=>MONTHS[k%12]+" "+mAR(Math.floor(k/12));
function mHash(s){let h=7;for(const c of s)h=(h*31+c.charCodeAt(0))%1000003;return"h"+h}
function moneyOpen(){tap();mLoad();if(M.pin&&!mOpen){mPin(tL("أدخل رمز مصروف البيت 🔒"),v=>{if(mHash(v)===M.pin){mOpen=true;closeM();mMon=mNowKey();go("money")}else returntL("الرمز غلط")},true);return}mMon=mNowKey();go("money");
 if(!M.asked){M.asked=1;mSave();setTimeout(()=>modal(`<div style="font-size:50px">🔒</div><h2>${tL("نقفل مصروف البيت؟")}</h2><p style="font-weight:600;color:#6a7395;margin:6px 0 12px">${tL("التطبيق بيلعب فيه الأولاد، فمنيح تحط رمز من 4 أرقام مشان ما حدا يشوف أو يغيّر المصروف غيرك.")}</p><button class="btn green" style="width:100%" onclick="mSetPin()">${tL("🔒 حط رمز")}</button><button class="btn white" style="width:100%;margin-top:8px" onclick="tap();closeM()">${tL("لاحقًا")}</button>`),300)}}
function mPin(title,cb,forgot){let v="";const draw=err=>modal(`<h2>${title}</h2><div class="pind">${[0,1,2,3].map(i=>`<i class="${i<v.length?"f":""}"></i>`).join("")}</div><p class="pine">${err||""}</p>
 <div class="pinp">${[1,2,3,4,5,6,7,8,9,"⌫",0,"✓"].map(k=>`<button onclick="mPinKey('${k}')">${typeof k==="number"?AR(k):k}</button>`).join("")}</div>
 ${forgot?`<button class="btn white" style="margin-top:8px;font-size:15px;padding:4px 14px" onclick="mForgot()">${tL("نسيت الرمز؟")}</button>`:`<button class="btn white" style="margin-top:8px;font-size:15px;padding:4px 14px" onclick="tap();closeM()">${tL("إلغاء")}</button>`}`);
 window.mPinKey=k=>{tap();if(k==="⌫")v=v.slice(0,-1);else if(k==="✓"){if(v.length<4)return;const r=cb(v);if(r){v="";draw(r);boo()}return}else if(v.length<4)v+=k;
  if(v.length===4&&k!=="✓"){const r=cb(v);if(r){v="";draw(r);boo();return}return}draw()};draw()}
function mSetPin(){tap();let first=null;mPin(tL("اختار رمز من 4 أرقام"),v=>{if(!first){first=v;setTimeout(()=>mPin(tL("أعد كتابة الرمز"),w=>{if(w!==first)returntL("الرمزين مو متل بعض");M.pin=mHash(w);mSave();mOpen=true;closeM();toast(tL("صار مصروف البيت مقفول 🔒"))}),50);return}})}
function mForgot(){modal(`<h2>${tL("نسيت الرمز؟")}</h2><p style="font-weight:600;color:#6a7395;margin:6px 0 12px">${tL("لحماية مصاريف البيت، ما فينا نرجّع الرمز. فيك تمسح المصروف كلّه وتبلّش من جديد.")}</p><div style="display:flex;gap:8px"><button class="btn white" style="flex:1" onclick="tap();closeM()">${tL("رجوع")}</button><button class="btn pink" style="flex:1" onclick="mWipe()">${tL("امسح وبلّش")}</button></div>`)}
function mWipe(){M={cur:M.cur,budget:0,pin:null,items:[],asked:1};mSave();mOpen=true;closeM();mMon=mNowKey();go("money");toast(tL("بلّشنا من جديد"))}
function mDraw(){mLoad();const it=M.items.filter(x=>mKey(x.t)===mMon),tot=it.reduce((a,b)=>a+b.a,0),prev=M.items.filter(x=>mKey(x.t)===mMon-1).reduce((a,b)=>a+b.a,0);
 const by=MCATS.map(c=>[c,it.filter(x=>x.c===c[0]).reduce((a,b)=>a+b.a,0)]).filter(x=>x[1]>0).sort((a,b)=>b[1]-a[1]);
 let ang=0;const R=54,C=2*Math.PI*R,donut=tot?by.map(([c,v])=>{const f=v/tot,s=`<circle r="${R}" cx="70" cy="70" fill="none" stroke="${c[3]}" stroke-width="24" stroke-dasharray="${f*C} ${C}" stroke-dashoffset="${-ang*C}" transform="rotate(-90 70 70)"/>`;ang+=f;return s}).join(""):`<circle r="${R}" cx="70" cy="70" fill="none" stroke="#e5eaf3" stroke-width="24"/>`;
 const pct=M.budget?Math.min(100,tot/M.budget*100):0;
 const days={};it.slice().sort((a,b)=>b.t-a.t).forEach(x=>{const d=new Date(x.t).toDateString();(days[d]=days[d]||[]).push(x)});
 $("mBody").innerHTML=`<div class="mnav"><button onclick="mMon--;mDraw();tap()">‹</button><b>${mName(mMon)}</b><button ${mMon>=mNowKey()?"disabled":""} onclick="mMon++;mDraw();tap()">›</button></div>
 <div class="card msum">${tL("<small>صرفنا هالشهر</small>")}<div class="mtot">${mMoney(tot)}</div>
 ${M.budget?`<div class="mbar ${pct>=100?"over":pct>=80?"warn":""}"><i style="width:${pct}%"></i></div>${tL("<small>{0} • الميزانية {1}</small>",pct>=100?tL("⚠️ تجاوزنا الميزانية بـ")+mMoney(tot-M.budget):tL("بقي من الميزانية ")+mMoney(M.budget-tot),mMoney(M.budget))}`:`<button class="mlink" onclick="mBudget()">${tL("🎯 حط ميزانية للشهر")}</button>`}
 ${prev?`<small class="mcmp">${tL("{0} من الشهر الماضي بـ{1}</small>",tot>prev?tL("🔺 أكتر"):tL("🔻 أقل"),mMoney(Math.abs(tot-prev)))}`:""}</div>
 ${tot?`<div class="card mchart"><svg viewBox="0 0 140 140">${donut}<text x="70" y="76" text-anchor="middle" font-size="20" font-weight="800" fill="#162048">${mAR(it.length)}</text></svg><div class="mleg">${by.map(([c,v])=>`<div><i style="background:${c[3]}"></i><span>${c[1]} ${c[2]}</span><b>${mMoney(v)}</b><small>${mAR(Math.round(v/tot*100))}%</small></div>`).join("")}</div></div>`:`<div class="card mempty"><div style="font-size:50px">📒</div>${tL("<b>ما في مصاريف هالشهر</b>")}<p>${tL("اكبس «＋ مصروف» تحت لتسجّل أول مصروف.")}</p></div>`}
 ${Object.entries(days).map(([d,xs])=>`<div class="mday">${new Date(d).toLocaleDateString(LANG!=="ar"?{en:"en-GB",de:"de-DE"}[LANG]||LANG:M.dig==="ar"?"ar-SY":"ar-SY-u-nu-latn",{weekday:"long",day:"numeric",month:"long"})}</div>`+xs.map(x=>{const c=MCATS.find(k=>k[0]===x.c)||MCATS[7];return`<div class="mit" onclick="mDel(${x.t})"><span class="mic" style="background:${c[3]}22">${c[1]}</span><div><b>${x.n?esc(x.n):c[2]}</b><small>${c[2]}</small></div><b class="mam">${mMoney(x.a)}</b></div>`}).join("")).join("")}`}
function mAdd(pre){tap();pre=pre||{};let cat=pre.c||"food";
 modal(`<h2>${tL("＋ مصروف جديد")}</h2><div class="mamt"><input id="mA" type="number" inputmode="decimal" placeholder="${tL("المبلغ")}" value="${pre.a||""}"><span>${tL(M.cur)}</span></div>
 <div class="mcats">${MCATS.map(c=>`<button data-c="${c[0]}" class="${c[0]===cat?"on":""}" onclick="mCat(this)"><span>${c[1]}</span>${c[2]}</button>`).join("")}</div>
 <input id="mN" class="mnote" placeholder="${tL("ملاحظة (اختياري): مثلاً خضرة من السوق")}" maxlength="40" value="${pre.n?esc(pre.n):""}">
 <div style="display:flex;gap:8px;margin-top:12px"><button class="btn white" style="flex:1" onclick="tap();closeM()">${tL("إلغاء")}</button><button class="btn green" style="flex:1" onclick="mSaveIt()">${tL("حفظ ✓")}</button></div>`);
 window.mCat=b=>{tap();document.querySelectorAll(".mcats button").forEach(x=>x.classList.remove("on"));b.classList.add("on")};setTimeout(()=>{const i=$("mA");i&&i.focus()},200)}
function mSaveIt(){const a=parseFloat(($("mA").value||"").replace(/[٠-٩]/g,d=>"٠١٢٣٤٥٦٧٨٩".indexOf(d)));if(!(a>0)){boo();toast(tL("اكتب المبلغ أولًا"));return}
 const c=(document.querySelector(".mcats button.on")||{}).dataset.c||"other",n=$("mN").value.trim();const now=Date.now(),t=(window.curScr==="money"&&mMon&&mMon!==mNowKey())?new Date(Math.floor(mMon/12),mMon%12,15,12).getTime():now;
 M.items.push({a,c,n,t:t+M.items.length%1000});mSave();closeM();yay();toast(tL("انضاف المصروف ✓"));if(window.curScr==="money")mDraw();
 if(M.budget){const tot=M.items.filter(x=>mKey(x.t)===mNowKey()).reduce((s,b)=>s+b.a,0);if(tot>=M.budget*.8&&tot-a<M.budget*.8)setTimeout(()=>toast(tL("⚠️ صرفنا 80٪ من ميزانية الشهر")),900)}}
function mDel(t){tap();const x=M.items.find(i=>i.t===t);if(!x)return;modal(`<h2>${tL("نمسح هالمصروف؟")}</h2><p style="font-weight:700;margin:6px 0 12px">${x.n?esc(x.n)+" • ":""}${mMoney(x.a)}</p><div style="display:flex;gap:8px"><button class="btn white" style="flex:1" onclick="tap();closeM()">${tL("لا")}</button><button class="btn pink" style="flex:1" onclick="M.items=M.items.filter(i=>i.t!==${t});mSave();closeM();mDraw();toast('${tL("انمسح")}')">${tL("امسح")}</button></div>`)}
function mBudget(){tap();modal(`<h2>${tL("🎯 ميزانية الشهر")}</h2><div class="mamt"><input id="mB" type="number" inputmode="decimal" placeholder="${tL("المبلغ")}" value="${M.budget||""}"><span>${tL(M.cur)}</span></div><div style="display:flex;gap:8px;margin-top:12px"><button class="btn white" style="flex:1" onclick="tap();closeM()">${tL("إلغاء")}</button><button class="btn green" style="flex:1" onclick="M.budget=parseFloat($('mB').value)||0;mSave();closeM();mDraw();tap()">${tL("حفظ")}</button></div>`)}
function mSettings(){tap();modal(`<h2>${tL("⚙️ إعدادات المصروف")}</h2><p style="font-weight:700;margin:4px 0">${tL("العملة")}</p><div class="mcurs">${MCUR.map(c=>`<button class="${c===M.cur?"on":""}" onclick="M.cur='${c}';mSave();closeM();mDraw();tap()">${tL(c)}</button>`).join("")}</div>
 <p style="font-weight:700;margin:4px 0">${tL("شكل الأرقام")}</p><div class="mcurs" style="grid-template-columns:1fr 1fr"><button class="${M.dig!=="ar"?"on":""}" onclick="M.dig='en';mSave();closeM();mDraw();tap()">123</button><button class="${M.dig==="ar"?"on":""}" onclick="M.dig='ar';mSave();closeM();mDraw();tap()">١٢٣</button></div>
 <div class="row" style="cursor:pointer" onclick="closeM();mBudget()">${tL("ميزانية الشهر")}<span>🎯</span></div>
 <div class="row" style="cursor:pointer" onclick="${M.pin?tL("M.pin=null;mSave();closeM();toast('انشال القفل')"):"closeM();mSetPin()"}">${M.pin?tL("شيل القفل"):tL("حط رمز قفل")}<span>🔒</span></div>
 <button class="btn white" style="margin-top:10px" onclick="tap();closeM()">${tL("إغلاق")}</button>`)}
document.addEventListener("visibilitychange",()=>{if(document.hidden){mOpen=false;if(window.curScr==="money"&&M&&M.pin){closeM();go("home")}}});
function mAddFrom(pre){mLoad();if(M.pin&&!mOpen){mPin(tL("أدخل رمز مصروف البيت 🔒"),v=>{if(mHash(v)===M.pin){mOpen=true;closeM();setTimeout(()=>mAdd(pre),120)}else returntL("الرمز غلط")},true);return}mAdd(pre)}

/* ===== 6) لعبة الكاسات ===== */
GPLAY.cups=function(A){let round=0,lives=3,busy=true;
 const play=()=>{const n=round<4?3:round<9?4:5,swaps=4+Math.min(14,round*2),speed=Math.max(170,520-round*35);
  A.style.background=`#7ab6e8 url(${IMGP}cups_bg.webp) center bottom/cover no-repeat`;
  const W=A.clientWidth,H=A.clientHeight,sc=Math.max(W/768,H/1376),off=H-1376*sc,cw=Math.min(96,(W-40)/n-10),ch=cw*1.18,cs=cw*.55,gap=(W-n*cw)/(n+1),pos=i=>gap+i*(cw+gap),ball=xrnd(n),
   cupTop=Math.max(90,off+1000*sc-ch),msgTop=Math.min(H-60,off+1120*sc);
  A.innerHTML=`<div class="cups-h">${tL("{0}{1} • جولة {2}","❤️".repeat(lives),"🤍".repeat(3-lives),AR(round+1))}</div><div class="cuptbl"></div>
   <div class="cupmsg" style="top:${msgTop}px">${tL("ركّز على العملة 👀")}</div>`;
  const tbl=A.querySelector(".cuptbl"),cups=[];let order=[...Array(n).keys()];
  for(let i=0;i<n;i++){const c=document.createElement("div");c.className="cup";c.style.cssText=`width:${cw}px;height:${ch}px;left:${pos(i)}px;top:${cupTop}px;--up:-${ch*.72}px;transition-duration:${speed}ms;background-image:url(${IMGP}cup.webp)`;tbl.appendChild(c);cups.push(c)}
  const coin=document.createElement("img");coin.className="cupcoin";coin.src=IMGP+"i_coin.webp";coin.style.cssText=`width:${cs}px;height:${cs}px;top:${cupTop+ch-cs-4}px;left:${pos(ball)+cw/2-cs/2}px`;tbl.appendChild(coin);
  cups[ball].classList.add("up");busy=true;
  const T=(f,ms)=>AG.timers.push(setTimeout(f,ms));
  T(()=>{cups[ball].classList.remove("up");T(()=>{coin.style.opacity=0},320);A.querySelector(".cupmsg").textContent=tL("🔀 لاحق الكاسة!");
   let k=0;const sw=()=>{if((!AG||AG.stop))return;if(k>=swaps){A.querySelector(".cupmsg").textContent=tL("وين العملة؟ 🤔");busy=false;return}
    let a=xrnd(n),b=xrnd(n);while(b===a)b=xrnd(n);[order[a],order[b]]=[order[b],order[a]];
    cups.forEach((c,ci)=>{const slot=order.indexOf(ci);c.style.left=pos(slot)+"px";c.style.zIndex=(ci===order[a]||ci===order[b])?3:1});beep(300+k*15,.04);k++;T(sw,speed+40)};sw()},1100);
  cups.forEach((c,ci)=>c.addEventListener("pointerdown",()=>{if(busy||(!AG||AG.stop))return;busy=true;const slot=order.indexOf(ci);
   coin.style.transition="none";coin.style.left=(pos(order.indexOf(ball))+cw/2-cs/2)+"px";coin.style.opacity=1;
   c.classList.add("up");if(ci===ball){yay();agAdd(3+round);A.querySelector(".cupmsg").textContent=tL("شاطر! 🎉");round++;T(()=>{if(!(!AG||AG.stop))play()},1100)}
   else{boo();lives--;T(()=>cups[ball].classList.add("up"),350);A.querySelector(".cupmsg").textContent=tL("أوووه! كانت هون 👆");
    T(()=>{if((!AG||AG.stop))return;if(lives<=0){AG.end=Date.now()}else play()},1500)}}))};
 play()};

/* ===== 7) عيدان الكبريت ===== */
const SEG={0:"abcdef",1:"bc",2:"abdeg",3:"abcdg",4:"bcfg",5:"acdfg",6:"acdefg",7:"abc",8:"abcdefg",9:"abcdfg"};
const SEGK="abcdefg";
function stParse(cells){const sym=c=>{if(c.t==="d"){if(!c.s.length)return"";const k=[...c.s].sort().join("");const d=Object.keys(SEG).find(x=>SEG[x]===k);return d==null?null:d}
  if(c.t==="o"){const h=c.s.includes("h"),v=c.s.includes("v");return h&&v?"+":h&&!v?"-":null}return"="};
 const v=cells.map(sym);if(v.includes(null))return null;const str=v.join("");const m=str.match(/^(\d+)([+-])(\d+)=(\d+)$/);if(!m)return null;
 const a=+m[1],b=+m[3],c=+m[4];return{ok:(m[2]==="+"?a+b:a-b)===c,str}}
function stMoves(cells){const out=[];cells.forEach((c,i)=>{if(c.t==="e")return;c.s.forEach(seg=>{cells.forEach((d,j)=>{if(d.t==="e")return;(d.t==="d"?SEGK.split(""):["h","v"]).forEach(ts=>{if(d.s.includes(ts))return;if(i===j&&ts===seg)return;
  const cp=cells.map(x=>({t:x.t,s:x.s.slice()}));cp[i].s=cp[i].s.filter(z=>z!==seg);cp[j].s.push(ts);out.push(cp)})})})});return out}
function stMake(){for(let tries=0;tries<200;tries++){const op=xrnd(2)?"+":"-";let a=xrnd(10),b=xrnd(10);if(op==="-"&&b>a)[a,b]=[b,a];const c=op==="+"?a+b:a-b;if(c>9&&xrnd(2))continue;
  const cells=[{t:"d",s:SEG[a].split("")},{t:"o",s:op==="+"?["h","v"]:["h"]},{t:"d",s:SEG[b].split("")},{t:"e",s:[]},...String(c).split("").map(d=>({t:"d",s:SEG[d].split("")}))];
  const bad=xshuf(stMoves(cells)).find(x=>{const r=stParse(x);return r&&!r.ok});if(bad)return bad}
 return null}
GPLAY.sticks=function(A){let solved=0;
 const play=()=>{let cells=stMake(),hold=null,moved=false;const start=cells.map(x=>({t:x.t,s:x.s.slice()}));
  const CW={d:62,o:52,e:46},H=110,PAD=10,width=cells.reduce((s,c)=>s+CW[c.t],0)+PAD*2;
  const segR=(t,k,x)=>{const L=40,T=8;if(t==="d")return{a:[x+11,4,L,T,0],b:[x+51,10,L,T,1],c:[x+51,56,L,T,1],d:[x+11,98,L,T,0],e:[x+5,56,L,T,1],f:[x+5,10,L,T,1],g:[x+11,51,L,T,0]}[k];
   if(t==="o")return{h:[x+6,51,L,T,0],v:[x+22,35,L,T,1]}[k]};
  const mimg=(cx,cy,len,vert)=>`<image href="${IMGP}match.webp" x="${cx-len/2}" y="${cy-5.5}" width="${len}" height="11" preserveAspectRatio="none"${vert?` transform="rotate(-90 ${cx} ${cy})"`:""}/>`;
  const stick=(r,cls,key)=>{const [x,y,L,T,vert]=r;const w=vert?T:L,h=vert?L:T;
   return`<g class="${cls}" data-k="${key}">${cls.includes("slot")?`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="3"/>`:mimg(x+w/2,y+h/2,L+4,vert)}<rect class="hit" x="${x-8}" y="${y-8}" width="${w+16}" height="${h+16}" fill="transparent"/></g>`};
  A.style.background=`#3e2723 url(${IMGP}sticks_bg.webp) center/cover no-repeat`;
  const draw=()=>{let x=PAD,svg="";cells.forEach((c,i)=>{if(c.t==="e"){svg+=mimg(x+23,43,34,0)+mimg(x+23,63,34,0)}
   else{const keys=c.t==="d"?SEGK.split(""):["h","v"];keys.forEach(k=>{const r=segR(c.t,k,x);if(c.s.includes(k))svg+=stick(r,"stk"+(hold&&hold.i===i&&hold.k===k?" held":""),i+":"+k);else if(hold)svg+=stick(r,"slot",i+":"+k)})}x+=CW[c.t]});
   A.innerHTML=`<div class="mlvl">${tL("حرّك عودًا واحدًا 🔥 لتصير المعادلة صحيحة")}</div><div class="stbox"><svg viewBox="0 0 ${width} ${H+8}">${svg}</svg></div>
    <div class="sthint">${hold?tL("اسحبه لمكان فاضي… أو اكبس على المكان 👇"):moved?"":tL("اسحب عود وحطّه بمكان تاني ✋")}</div><div class="agbtns" style="width:84%"><button class="btn white" onclick="stReset()">${tL("↩️ رجّع")}</button><button class="btn white" onclick="stSkip()">${tL("⏭️ غيرها (-10ث)")}</button></div>`;
   bindEv()};
  const place=(ii,k)=>{cells[hold.i].s=cells[hold.i].s.filter(z=>z!==hold.k);cells[ii].s.push(k);hold=null;moved=true;draw();
   const r=stParse(cells);if(r&&r.ok){yay();solved++;agAdd(5);A.querySelector(".stbox").classList.add("win");AG.timers.push(setTimeout(()=>{if(!(!AG||AG.stop))play()},1200))}
   else{boo();A.querySelector(".sthint").textContent=tL("لسا مو صح… اكبس «رجّع» وجرّب غير عود");A.querySelector(".stbox").classList.add("no")}};
  const bindEv=()=>{A.querySelectorAll("g.stk").forEach(g=>g.addEventListener("pointerdown",e=>{if((!AG||AG.stop)||moved)return;e.preventDefault();
    const [i,k]=g.dataset.k.split(":"),ii=+i,was=hold&&hold.i===ii&&hold.k===k;tap();hold={i:ii,k};draw();
    const vert=segR(cells[ii].t,k,0)[4],gh=document.createElement("div");gh.className="stghost"+(vert?" v":"");gh.style.backgroundImage=`url(${IMGP}match.webp)`;document.body.appendChild(gh);
    const x0=e.clientX,y0=e.clientY;let far=false,tgt=null;
    const near=(x,y)=>{let best=null,bd=48;A.querySelectorAll("g.slot").forEach(sl=>{const r=sl.querySelector("rect").getBoundingClientRect(),d=Math.hypot(r.x+r.width/2-x,r.y+r.height/2-y);if(d<bd){bd=d;best=sl}});return best};
    const mv=ev=>{if(!far&&Math.hypot(ev.clientX-x0,ev.clientY-y0)>8){far=true;gh.style.display="block";const h=A.querySelector("g.held");h&&h.classList.add("drag")}
     if(far){gh.style.left=ev.clientX+"px";gh.style.top=ev.clientY+"px";const n=near(ev.clientX,ev.clientY);if(n!==tgt){tgt&&tgt.classList.remove("hot");tgt=n;tgt&&tgt.classList.add("hot")}}};
    const up=()=>{document.removeEventListener("pointermove",mv);document.removeEventListener("pointerup",up);document.removeEventListener("pointercancel",up);gh.remove();if((!AG||AG.stop))return;
     if(far){if(tgt){const [jj,kk]=tgt.dataset.k.split(":");place(+jj,kk)}else{hold=null;draw()}}else if(was){hold=null;draw()}};
    document.addEventListener("pointermove",mv);document.addEventListener("pointerup",up);document.addEventListener("pointercancel",up)}));
   A.querySelectorAll("g.slot").forEach(g=>g.addEventListener("pointerdown",()=>{if(!hold||(!AG||AG.stop))return;const [jj,kk]=g.dataset.k.split(":");place(+jj,kk)}))};
  {const mine=cells;AG.timers.push(setTimeout(()=>{if(AG&&!AG.stop&&cells===mine&&!moved&&window.tlPeek)tlPeek("idea",tL("جرّب غير عود… أو اكبس «غيرها» 💡"),2400)},30000))}
  window.stReset=()=>{tap();cells=start.map(x=>({t:x.t,s:x.s.slice()}));hold=null;moved=false;draw()};
  window.stSkip=()=>{tap();AG.end-=10000;play()};
  draw()};
 play()};
