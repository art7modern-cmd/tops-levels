/* ركن الصغار 🕌 — الوضوء والصلاة مع جدّو وسامي ولولو (يُحمَّل أونلاين) */
(function(){
const IMG=LV_BASE+"modules/kids/img/",I=n=>IMG+n+".webp?v=1";
if(!document.getElementById("kidsCss")){const st=document.createElement("style");st.id="kidsCss";st.textContent=`
.kd{width:100%;max-width:460px;padding:6px 14px 20px;display:flex;flex-direction:column;align-items:center;gap:12px}
.kd .jrow{display:flex;align-items:flex-end;gap:8px;width:100%}
.kd .jrow img{width:96px;flex:none;filter:drop-shadow(0 3px 0 #16204830)}
.kd .bub{flex:1;background:#fff;border:2.5px solid var(--navy);border-radius:20px 20px 20px 4px;padding:10px 12px;font-weight:800;font-size:17px;line-height:1.55;box-shadow:0 4px 0 var(--navy);margin-bottom:22px}
.kd .lc{width:100%;display:flex;align-items:center;gap:12px;border:2.5px solid var(--navy);border-radius:24px;padding:10px 12px;box-shadow:0 5px 0 var(--navy);cursor:pointer;color:#fff;background:var(--g)}
.kd .lc:active{transform:translateY(3px);box-shadow:0 2px 0 var(--navy)}
.kd .lc .ic{width:84px;height:84px;flex:none;border-radius:18px;border:2.5px solid var(--navy);background:#fff center/cover no-repeat}
.kd .lc b{font-size:24px;font-weight:900;display:block}.kd .lc small{font-size:14px;font-weight:700;opacity:.95;display:block;line-height:1.4}
.kd .lc .ok{margin-inline-start:auto;font-size:26px}
.kd .lc.lk{filter:grayscale(.55);opacity:.8}
.kd .stage{position:relative;width:100%;aspect-ratio:1/1;border:3px solid var(--navy);border-radius:26px;overflow:hidden;background:#eaf6ff center/cover no-repeat;box-shadow:0 5px 0 var(--navy)}
.kd .stage img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;transition:opacity .35s}
.kd .stage .fig{inset:auto 0 0 0;height:88%;object-position:center bottom}
.kd .stage .num{position:absolute;top:10px;right:10px;background:var(--navy);color:#fff;font-weight:900;font-size:16px;border-radius:14px;padding:2px 12px}
.kd .card{width:100%;background:#fff;border:2.5px solid var(--navy);border-radius:22px;padding:12px 14px;box-shadow:0 4px 0 var(--navy);text-align:center}
.kd .card h3{font-size:23px;font-weight:900;margin:0 0 4px}
.kd .card p{font-size:18px;font-weight:700;line-height:1.7;margin:0;color:#2b3560}
.kd .say{display:inline-block;margin-top:8px;background:#fff6d6;border:2px dashed #e0a800;border-radius:14px;padding:6px 12px;font-weight:900;font-size:19px;color:#7a4b00;line-height:1.6}
.kd .tip{font-size:14px;font-weight:800;color:#1e8c6e;margin-top:8px}
.kd .dots{display:flex;gap:5px;flex-wrap:wrap;justify-content:center}
.kd .dots i{width:11px;height:11px;border-radius:50%;background:#c9d3ea;border:1.5px solid var(--navy)}.kd .dots i.on{background:#ffc928;transform:scale(1.25)}
.kd .nav{display:flex;gap:10px;width:100%}.kd .nav .btn{flex:1;padding:10px 0;font-size:21px}
.kd .who{display:flex;gap:8px;background:#ffffffaa;border:2.5px solid var(--navy);border-radius:18px;padding:4px}
.kd .who button{font-family:inherit;font-weight:900;font-size:17px;border:0;border-radius:14px;padding:6px 16px;background:none;color:var(--navy);cursor:pointer}
.kd .who button.on{background:var(--navy);color:#fff}
.kd .qopts{display:flex;flex-direction:column;gap:9px;width:100%}
.kd .qopts .opt{font-size:19px;min-height:54px}
.kd .qopts .opt.ok{background:#8ee68a}.kd .qopts .opt.no{background:#ffb3a8}
.kd .tbl{width:100%;display:grid;grid-template-columns:repeat(5,1fr);gap:6px}
.kd .tbl div{background:#fff;border:2px solid var(--navy);border-radius:14px;padding:6px 2px;text-align:center;font-weight:900;font-size:14px;line-height:1.3}
.kd .tbl b{display:block;font-size:24px;color:#1e8c6e}
.kd .pop{animation:kdPop .45s cubic-bezier(.3,1.6,.5,1)}@keyframes kdPop{from{transform:scale(.85);opacity:0}to{transform:none;opacity:1}}
`;document.head.appendChild(st)}

const WUDU=[
 ["النيّة والبسملة","ننوي الوضوء بقلوبنا، ثم نقول:","بسمِ الله","",1],
 ["غسل الكفّين","نغسل كفّينا جيدًا، ونخلّل بين الأصابع.","","ثلاث مرات 🖐️","لا نُسرف في الماء 💧"],
 ["المضمضة","نضع الماء في الفم، نحرّكه، ثم نُخرجه.","","ثلاث مرات 👄"],
 ["الاستنشاق","نُدخل الماء إلى الأنف بلطف، ثم نُخرجه.","","ثلاث مرات 👃"],
 ["غسل الوجه","نغسل الوجه كلّه: من الجبهة إلى الذقن، ومن الأذن إلى الأذن.","","ثلاث مرات 😊"],
 ["غسل اليدين إلى المرفقين","نغسل اليد اليمنى حتى المرفق، ثم اليد اليسرى.","","ثلاث مرات 💪","نبدأ دائمًا باليمين 👉"],
 ["مسح الرأس","نمسح الرأس بيدين مبلولتين: من الأمام إلى الخلف، ثم نرجع.","","مرة واحدة 🙂"],
 ["مسح الأذنين","نمسح داخل الأذنين بالسبّابة، وخلفهما بالإبهام.","","مرة واحدة 👂"],
 ["غسل القدمين","نغسل القدم اليمنى حتى الكعبين، ثم القدم اليسرى.","","ثلاث مرات 🦶","ننتبه لما بين الأصابع 👀"],
 ["الدعاء بعد الوضوء","نرفع السبّابة ونقول:","أشهدُ أن لا إله إلا الله، وأشهدُ أنّ محمدًا رسولُ الله","","صار وضوءنا جاهزًا للصلاة ✨"]];
// [عنوان, شرح, ماذا نقول, رقم صورة الوضعية, تلميح]
const SALAH=[
 ["الوقوف للقبلة","نقف على السجادة باتجاه القبلة، وننوي الصلاة بقلوبنا.","",1,"ننظر إلى مكان السجود 👀"],
 ["تكبيرة الإحرام","نرفع اليدين بجانب الأذنين ونقول:","الله أكبر",2,"هكذا تبدأ الصلاة ✨"],
 ["القيام والقراءة","نضع اليد اليمنى فوق اليسرى على الصدر، ونقرأ الفاتحة، ثم سورة قصيرة.","",3,"مثل: سورة الإخلاص أو الكوثر 📖"],
 ["الركوع","نقول «الله أكبر» وننحني، ونضع اليدين على الركبتين ونقول:","سبحانَ ربّيَ العظيم",4,"ثلاث مرات"],
 ["الرفع من الركوع","نرفع ونقف مستقيمين ونقول:","سمعَ اللهُ لمن حمِده، ربّنا ولكَ الحمد",5],
 ["السجود","نقول «الله أكبر» ونسجد: الجبهة والأنف واليدان والركبتان وأصابع القدمين على الأرض، ونقول:","سبحانَ ربّيَ الأعلى",6,"ثلاث مرات"],
 ["الجلوس بين السجدتين","نقول «الله أكبر» ونجلس بهدوء، ونقول:","ربِّ اغفرْ لي",7],
 ["السجدة الثانية","نقول «الله أكبر» ونسجد مرة ثانية مثل الأولى.","سبحانَ ربّيَ الأعلى",6,"هكذا أكملنا ركعة كاملة! 🌟 ثم نقوم للركعة التالية ونعيد نفس الخطوات"],
 ["التشهّد","بعد الركعة الثانية نجلس، ونقرأ التحيّات، ونرفع السبّابة فقط.","التحيّاتُ لله…",8,"جدّو أو بابا يعلّمك التحيّات كاملة 🤲"],
 ["التسليم يمينًا","في آخر الصلاة نلتفت إلى اليمين ونقول:","السلامُ عليكم ورحمةُ الله",9],
 ["التسليم يسارًا","ثم نلتفت إلى اليسار ونقول:","السلامُ عليكم ورحمةُ الله",10,"تقبّل الله صلاتك! 🤍"]];

const P=()=>{let p=null;try{p=players[cur]}catch(e){}p=p||(window.__kidsP=window.__kidsP||{});p.kids=p.kids||{};return p};
const save=()=>{try{persist()}catch(e){}};
const pre=a=>a.forEach(n=>{const im=new Image();im.src=I(n)});
let B,view="home",step=0,who="s",quiz=null;
const back=()=>{if(view==="home")return false;tap();home();return true};
function hookBack(){window.__kidsBack=()=>window.curScr==="xmod"&&window.__kidsOn&&back();
 if(!window.__kidsWrap){window.__kidsWrap=1;const ob=window.goBack;window.goBack=function(){if(window.__kidsBack&&window.__kidsBack())return;ob()}}
 const x=document.querySelector("#xmod .xbtn");if(x)x.onclick=()=>{if(back())return;window.__kidsOn=0;tap();go("home")}}

function home(){view="home";const d=P().kids;
 B.innerHTML=`<div class="kd pop">
  <div class="jrow"><img src="${I("j1")}"><div class="bub">أهلًا يا أبطال! 👋<br>أنا جدّو، وسأعلّمكم مع سامي ولولو الوضوء والصلاة خطوة خطوة.</div></div>
  <div class="lc" style="--g:linear-gradient(135deg,#4fb3ff,#1f6fd1)" onclick="tap();__kids.lesson('w')"><div class="ic" style="background-image:url(${I("w5")})"></div><div><b class="stroke">الوضوء</b><small>١٠ خطوات سهلة 💧</small></div><span class="ok">${d.w?"⭐":""}</span></div>
  <div class="lc" style="--g:linear-gradient(135deg,#4fc3a1,#1e8c6e)" onclick="tap();__kids.lesson('p')"><div class="ic" style="background-image:url(${I("s6")});background-color:#fdf3e1;background-size:contain"></div><div><b class="stroke">الصلاة</b><small>مع سامي أو لولو 🧎</small></div><span class="ok">${d.p?"⭐":""}</span></div>
  <div class="lc" style="--g:linear-gradient(135deg,#ffb74d,#f08a1c)" onclick="tap();__kids.lesson('q')"><div class="ic" style="background-image:url(${I("j2")});background-size:contain;background-color:#fff8e6"></div><div><b class="stroke">اختبر نفسك</b><small>أسئلة سريعة 🎯</small></div><span class="ok">${d.q?"🏆":""}</span></div>
  <div class="lc lk" onclick="tap();toast('📖 قريبًا إن شاء الله ✨')"><div class="ic" style="background:#fff;display:grid;place-items:center;font-size:40px">📖</div><div><b class="stroke">قصار السور والأدعية</b><small>قريبًا 🔒</small></div></div>
  <div class="tbl">${[["الفجر",2],["الظهر",4],["العصر",4],["المغرب",3],["العشاء",4]].map(([n,k])=>`<div>${n}<b>${k}</b>${k===2?"ركعتان":"ركعات"}</div>`).join("")}</div>
 </div>`;try{B.parentElement.scrollTop=0}catch(e){}}

function lesson(t){if(t==="q")return startQuiz();view=t;step=0;
 pre(t==="w"?[1,2,3,4,5,6,7,8,9,10].map(i=>"w"+i):["bg",...[1,2,3,4,5,6,7,8,9,10].map(i=>who+i)]);draw()}
function draw(){const W=view==="w",L=W?WUDU:SALAH,s=L[step],n=L.length,last=step===n-1;
 let say=s[2],tip=W?(s[3]?`<div class="tip">🔁 ${s[3]}</div>`:"")+(s[4]&&s[4]!==1?`<div class="tip">${s[4]}</div>`:""):(s[4]?`<div class="tip">${s[4]}</div>`:"");
 const stage=W?`<div class="stage" style="background:#dff1ff"><img src="${I("w"+(step+1))}"><span class="num">${step+1} / ${n}</span></div>`
  :`<div class="stage" style="background-image:url(${I("bg")})"><img class="fig" src="${I(who+s[3])}"><span class="num">${step+1} / ${n}</span></div>`;
 B.innerHTML=`<div class="kd">
  ${W?"":`<div class="who"><button class="${who==="s"?"on":""}" onclick="tap();__kids.who('s')">👦 سامي</button><button class="${who==="l"?"on":""}" onclick="tap();__kids.who('l')">👧 لولو</button></div>`}
  ${stage}
  <div class="card pop"><h3>${s[0]}</h3><p>${s[1]}</p>${say?`<div class="say">«${say}»</div>`:""}${tip}</div>
  <div class="dots">${L.map((_,i)=>`<i class="${i===step?"on":""}"></i>`).join("")}</div>
  <div class="nav"><button class="btn white" onclick="tap();__kids.go(-1)" ${step?"":"style='visibility:hidden'"}>→ السابق</button>
  <button class="btn ${last?"green":"blue"}" onclick="tap();__kids.go(1)">${last?"أنهيت ✅":"التالي ←"}</button></div>
 </div>`;swipe()}
function swipe(){const st=B.querySelector(".stage");if(!st)return;let x0=null;
 st.addEventListener("touchstart",e=>{x0=e.touches[0].clientX},{passive:true});
 st.addEventListener("touchend",e=>{if(x0==null)return;const dx=e.changedTouches[0].clientX-x0;x0=null;if(Math.abs(dx)>50){tap();go1(dx<0?-1:1)}})}
function go1(d){const L=view==="w"?WUDU:SALAH;const n=step+d;if(n<0)return;if(n>=L.length)return done();step=n;draw()}
function done(){const p=P(),first=!p.kids[view];p.kids[view]=1;save();
 const W=view==="w";B.innerHTML=`<div class="kd pop" style="text-align:center">
  <img src="${I("j2")}" style="width:170px;filter:drop-shadow(0 4px 0 #16204830)">
  <div class="card"><h3>${W?"أحسنت يا بطل! 🌟":"تقبّل الله منك! 🤍"}</h3><p>${W?"تعلّمت الوضوء كاملًا. الآن أنت جاهز للصلاة 🧎":"تعلّمت خطوات الصلاة. صلِّ مع أهلك كل يوم، وجدّو فخور بك 😊"}</p>${first?`<div class="say">⭐ نجمة جديدة في ركن الصغار</div>`:""}</div>
  <div class="nav"><button class="btn white" onclick="tap();__kids.lesson('${view}')">🔁 من جديد</button><button class="btn green" onclick="tap();__kids.home()">${W?"إلى الصلاة 🧎":"رجوع 🏠"}</button></div></div>`;
 if(W)B.querySelector(".btn.green").onclick=()=>{tap();lesson("p")};try{confetti()}catch(e){}}

/* ---- اختبر نفسك ---- */
function shuffle(a){a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a}
function startQuiz(){view="q";const qs=[];
 shuffle([0,1,2,3,4,5,6,7,8,9]).slice(0,3).forEach(i=>qs.push({img:"w"+(i+1),bg:0,a:WUDU[i][0],pool:WUDU.map(x=>x[0]),q:"ماذا يفعل سامي في الصورة؟"}));
 shuffle([0,1,2,3,4,5,6,8,9]).slice(0,3).forEach(i=>qs.push({img:(Math.random()<.5?"s":"l")+SALAH[i][3],bg:1,a:SALAH[i][0],pool:[...new Set(SALAH.map(x=>x[0]).filter(x=>x!=="السجدة الثانية"))],q:"ما اسم هذه الحركة في الصلاة؟"}));
 qs.push({q:"كم ركعة في صلاة المغرب؟",a:"٣ ركعات",opts:["٢ ركعتان","٣ ركعات","٤ ركعات"]});
 qs.push({q:"بماذا نبدأ في غسل اليدين والقدمين؟",a:"باليمين",opts:["باليمين","باليسار","لا فرق"]});
 qs.push({q:"ماذا نقول في السجود؟",a:"سبحانَ ربّيَ الأعلى",opts:["سبحانَ ربّيَ العظيم","سبحانَ ربّيَ الأعلى","ربِّ اغفرْ لي"]});
 quiz={L:shuffle(qs).slice(0,7),i:0,ok:0};pre(quiz.L.filter(x=>x.img).map(x=>x.img));qDraw()}
function qDraw(){const z=quiz,q=z.L[z.i];
 if(!q.opts)q.opts=shuffle([q.a,...shuffle(q.pool.filter(x=>x!==q.a)).slice(0,2)]);
 B.innerHTML=`<div class="kd">
  <div class="dots">${z.L.map((_,i)=>`<i class="${i===z.i?"on":""}"></i>`).join("")}</div>
  ${q.img?`<div class="stage" style="${q.bg?`background-image:url(${I("bg")})`:"background:#dff1ff"};max-width:300px"><img class="${q.bg?"fig":""}" src="${I(q.img)}"></div>`:`<img src="${I("j1")}" style="width:120px">`}
  <div class="card pop"><h3>${q.q}</h3></div>
  <div class="qopts">${q.opts.map((o,k)=>`<button class="opt" onclick="__kids.ans(${k},this)">${o}</button>`).join("")}</div></div>`}
function ans(k,el){const z=quiz,q=z.L[z.i];if(z.lock)return;z.lock=1;const good=q.opts[k]===q.a;
 tap();
 el.classList.add(good?"ok":"no");if(!good)[...B.querySelectorAll(".opt")].forEach(b=>{if(b.textContent===q.a)b.classList.add("ok")});
 if(good)z.ok++;setTimeout(()=>{z.lock=0;z.i++;if(z.i<z.L.length)qDraw();else qEnd()},good?750:1500)}
function qEnd(){const z=quiz,n=z.L.length,full=z.ok===n;if(z.ok>=n-1){P().kids.q=1;save()}
 B.innerHTML=`<div class="kd pop" style="text-align:center">
  <img src="${I(z.ok>=n-2?"j2":"j1")}" style="width:160px">
  <div class="card"><h3>${z.ok} من ${n} ${full?"🏆":z.ok>=n-2?"🌟":"💪"}</h3><p>${full?"ممتاز! جدّو فخور بك جدًا!":z.ok>=n-2?"أحسنت! قريب جدًا من العلامة الكاملة.":"لا بأس، راجع الدرس مع جدّو وحاول من جديد."}</p></div>
  <div class="nav"><button class="btn white" onclick="tap();__kids.home()">رجوع 🏠</button><button class="btn green" onclick="tap();__kids.lesson('q')">🔁 مرة ثانية</button></div></div>`;
 try{full&&confetti()}catch(e){}}

window.__kids={lesson,home,go:go1,ans,who:w=>{who=w;pre([1,2,3,4,5,6,7,8,9,10].map(i=>w+i));draw()}};
TOPS.section("kids",box=>{B=box;window.__kidsOn=1;hookBack();pre(["j1","j2","w5","s6"]);home()});
})();
