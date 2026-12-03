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
 ["التشهّد","بعد الركعة الثانية نجلس، ونقرأ التحيّات، ونرفع السبّابة فقط.","التحيّاتُ لله…",8,"📖 تعلّم التحيّات كاملة في «جلسة مع جدّو»"],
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
  <div class="lc" style="--g:linear-gradient(135deg,#b388ff,#7c4dff)" onclick="tap();__kids.lesson('j')"><div class="ic" style="background-image:url(${I("s7")});background-color:#fdf3e1;background-size:contain"></div><div><b class="stroke">جلسة مع جدّو</b><small>التحيّات وقصار السور والأدعية 📖</small></div><span class="ok">${Object.keys(d.j||{}).length?"⭐"+Object.keys(d.j).length:""}</span></div>
  <div class="tbl">${[["الفجر",2],["الظهر",4],["العصر",4],["المغرب",3],["العشاء",4]].map(([n,k])=>`<div>${n}<b>${k}</b>${k===2?"ركعتان":"ركعات"}</div>`).join("")}</div>
 </div>`;try{B.parentElement.scrollTop=0}catch(e){}}

function lesson(t,k){if(t==="q")return startQuiz();if(t==="j")return majlis(k);view=t;step=0;
 pre(t==="w"?[1,2,3,4,5,6,7,8,9,10].map(i=>"w"+i):["bg",...[1,2,3,4,5,6,7,8,9,10].map(i=>who+i)]);draw()}
function draw(){const W=view==="w",L=W?WUDU:SALAH,s=L[step],n=L.length,last=step===n-1;
 let say=s[2],tip=W?(s[3]?`<div class="tip">🔁 ${s[3]}</div>`:"")+(s[4]&&s[4]!==1?`<div class="tip">${s[4]}</div>`:""):(s[4]?`<div class="tip" ${s[4].includes("جلسة")?`style="text-decoration:underline;cursor:pointer" onclick="tap();__kids.lesson('j','tah')"`:""}>${s[4]}</div>`:"");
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

/* ---- جلسة مع جدّو: التحيّات وقصار السور والأدعية ---- */
const MJ=[
 {k:"tah",t:"التحيّات",e:"🤲",j:"يا أولاد، هذه التحيّات. نقرؤها ونحن جالسون في آخر الصلاة، وفي الجلسة بعد الركعة الثانية.",
  l:["التحيّاتُ لله، والصلواتُ والطيّبات،","السلامُ عليكَ أيُّها النبيُّ ورحمةُ اللهِ وبركاتُه،","السلامُ علينا وعلى عبادِ اللهِ الصالحين،","أشهدُ أن لا إلهَ إلا الله،","وأشهدُ أنَّ محمدًا عبدُه ورسولُه."],
  x:{t:"وفي آخر الصلاة نزيد الصلاة على النبي ﷺ:",l:["اللهمَّ صلِّ على محمدٍ وعلى آلِ محمد،","كما صلّيتَ على إبراهيمَ وعلى آلِ إبراهيم، إنّكَ حميدٌ مجيد.","اللهمَّ بارِكْ على محمدٍ وعلى آلِ محمد،","كما باركتَ على إبراهيمَ وعلى آلِ إبراهيم، إنّكَ حميدٌ مجيد."]}},
 {k:"fat",t:"الفاتحة",e:"📖",q:1,j:"الفاتحة أعظم سورة في القرآن، ونقرؤها في كل ركعة من الصلاة.",
  l:["بِسْمِ اللَّهِ الرَّحْمَنِ الرَّحِيمِ ﴿١﴾","الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ ﴿٢﴾","الرَّحْمَنِ الرَّحِيمِ ﴿٣﴾","مَالِكِ يَوْمِ الدِّينِ ﴿٤﴾","إِيَّاكَ نَعْبُدُ وَإِيَّاكَ نَسْتَعِينُ ﴿٥﴾","اهْدِنَا الصِّرَاطَ الْمُسْتَقِيمَ ﴿٦﴾","صِرَاطَ الَّذِينَ أَنْعَمْتَ عَلَيْهِمْ غَيْرِ الْمَغْضُوبِ عَلَيْهِمْ وَلَا الضَّالِّينَ ﴿٧﴾"]},
 {k:"ikh",t:"الإخلاص",e:"☝️",q:1,j:"سورة قصيرة جميلة تعلّمنا أنّ الله واحد لا شريك له.",
  l:["بِسْمِ اللَّهِ الرَّحْمَنِ الرَّحِيمِ","قُلْ هُوَ اللَّهُ أَحَدٌ ﴿١﴾","اللَّهُ الصَّمَدُ ﴿٢﴾","لَمْ يَلِدْ وَلَمْ يُولَدْ ﴿٣﴾","وَلَمْ يَكُنْ لَهُ كُفُوًا أَحَدٌ ﴿٤﴾"]},
 {k:"kaw",t:"الكوثر",e:"🌊",q:1,j:"أقصر سورة في القرآن، ثلاث آيات فقط. تحفظونها بسرعة!",
  l:["بِسْمِ اللَّهِ الرَّحْمَنِ الرَّحِيمِ","إِنَّا أَعْطَيْنَاكَ الْكَوْثَرَ ﴿١﴾","فَصَلِّ لِرَبِّكَ وَانْحَرْ ﴿٢﴾","إِنَّ شَانِئَكَ هُوَ الْأَبْتَرُ ﴿٣﴾"]},
 {k:"asr",t:"العصر",e:"⏳",q:1,j:"سورة العصر تعلّمنا أن نعمل الخير، وأن ننصح بعضنا بالحق والصبر.",
  l:["بِسْمِ اللَّهِ الرَّحْمَنِ الرَّحِيمِ","وَالْعَصْرِ ﴿١﴾","إِنَّ الْإِنْسَانَ لَفِي خُسْرٍ ﴿٢﴾","إِلَّا الَّذِينَ آمَنُوا وَعَمِلُوا الصَّالِحَاتِ وَتَوَاصَوْا بِالْحَقِّ وَتَوَاصَوْا بِالصَّبْرِ ﴿٣﴾"]},
 {k:"fal",t:"الفلق",e:"🌅",q:1,j:"نقرأ الفلق والناس في الصباح والمساء وقبل النوم، فيحفظنا الله.",
  l:["بِسْمِ اللَّهِ الرَّحْمَنِ الرَّحِيمِ","قُلْ أَعُوذُ بِرَبِّ الْفَلَقِ ﴿١﴾","مِنْ شَرِّ مَا خَلَقَ ﴿٢﴾","وَمِنْ شَرِّ غَاسِقٍ إِذَا وَقَبَ ﴿٣﴾","وَمِنْ شَرِّ النَّفَّاثَاتِ فِي الْعُقَدِ ﴿٤﴾","وَمِنْ شَرِّ حَاسِدٍ إِذَا حَسَدَ ﴿٥﴾"]},
 {k:"nas",t:"الناس",e:"🛡️",q:1,j:"آخر سورة في القرآن. نستعيذ فيها بالله من كل شرّ.",
  l:["بِسْمِ اللَّهِ الرَّحْمَنِ الرَّحِيمِ","قُلْ أَعُوذُ بِرَبِّ النَّاسِ ﴿١﴾","مَلِكِ النَّاسِ ﴿٢﴾","إِلَهِ النَّاسِ ﴿٣﴾","مِنْ شَرِّ الْوَسْوَاسِ الْخَنَّاسِ ﴿٤﴾","الَّذِي يُوَسْوِسُ فِي صُدُورِ النَّاسِ ﴿٥﴾","مِنَ الْجِنَّةِ وَالنَّاسِ ﴿٦﴾"]},
 {k:"dua",t:"أدعية يومية",e:"🌙",d:1,j:"وهذه أدعية صغيرة نقولها كل يوم. جرّبوا أن تحفظوا دعاءً كل يوم!",
  l:[["🍽️ قبل الأكل","بسمِ الله"],["😋 بعد الأكل","الحمدُ للهِ الذي أطعمَني هذا ورزقَنيه من غيرِ حولٍ منّي ولا قوّة"],["😴 قبل النوم","باسمِكَ اللهمَّ أموتُ وأحيا"],["🌞 عند الاستيقاظ","الحمدُ للهِ الذي أحيانا بعدَ ما أماتَنا وإليه النُّشور"],["🚪 عند الخروج من البيت","بسمِ الله، توكّلتُ على الله، ولا حولَ ولا قوّةَ إلا بالله"],["🚿 قبل دخول الحمّام","اللهمَّ إنّي أعوذُ بكَ من الخُبُثِ والخبائث"],["✨ بعد الخروج من الحمّام","غُفرانَك"],["👨‍👩‍👧 للوالدين","ربِّ ارحمْهما كما ربّياني صغيرًا"],["📚 قبل الدرس","ربِّ زِدْني علمًا"]]}];
let mk="tah",mHide=false;
function majlis(k){view="j";if(k)mk=k;mHide=false;pre(["bg","mj1","mj2","mj3"]);mDraw()}
function mDraw(){const T=MJ.find(x=>x.k===mk),got=P().kids.j||{},sc=T.d?"mj3":T.q?"mj2":"mj1";
 const lines=T.d?T.l.map(([w,t],i)=>`<div class="ml du" data-i="${i}"><small>${w}</small><span>${t}</span></div>`).join("")
  :T.l.map((t,i)=>`<div class="ml${T.q?" qr":""}" data-i="${i}"><span>${t}</span></div>`).join("")+(T.x?`<p class="mx">${T.x.t}</p>`+T.x.l.map((t,i)=>`<div class="ml" data-i="x${i}"><span>${t}</span></div>`).join(""):"");
 B.innerHTML=`<div class="kd">
  <div class="stage mj" style="background-image:url(${I("bg")})">
   <img class="kl" src="${I("l7")}"><img class="ks" src="${I("s7")}"><img class="jd" src="${I("j1")}"><img class="scene" src="${I(sc)}" onerror="this.remove()">
  </div>
  <div class="mchips">${MJ.map(x=>`<button class="${x.k===mk?"on":""}" onclick="tap();__kids.mj('${x.k}')">${x.e} ${x.t}${got[x.k]?" ⭐":""}</button>`).join("")}</div>
  <div class="jrow"><img src="${I("j1")}" style="width:64px"><div class="bub" style="font-size:16px;margin-bottom:10px">${T.j}</div></div>
  <div class="card mtext pop ${mHide?"hid":""}"><h3>${T.q?"سورة "+T.t:T.t}</h3>${lines}</div>
  <div class="nav"><button class="btn white" onclick="tap();__kids.mhide()">${mHide?"👀 أظهر الكل":"🙈 اختبر حفظك"}</button>
  <button class="btn ${got[mk]?"white":"green"}" onclick="tap();__kids.mgot()">${got[mk]?"⭐ محفوظة":"حفظتها ⭐"}</button></div>
  ${mHide?`<div class="tip" style="text-align:center">اقرأ من حفظك، ثم المس السطر لترى إن كنت على صواب 👆</div>`:`<div class="tip" style="text-align:center">المس أي سطر لتلوّنه وتقرأ معه 👆</div>`}
 </div>`;
 B.querySelectorAll(".ml").forEach(el=>el.onclick=()=>{tap();if(mHide)el.classList.toggle("show");else{B.querySelectorAll(".ml.on").forEach(x=>x!==el&&x.classList.remove("on"));el.classList.toggle("on")}});
 const c=B.querySelector(".mchips .on");c&&c.scrollIntoView({inline:"center",block:"nearest"})}
function mgot(){const p=P();p.kids.j=p.kids.j||{};if(p.kids.j[mk]){delete p.kids.j[mk];save();mDraw();return}
 p.kids.j[mk]=1;save();try{confetti()}catch(e){}toast("⭐ ما شاء الله! جدّو فخور بك");const i=MJ.findIndex(x=>x.k===mk);setTimeout(()=>{if(view==="j"){mDraw()}},300)}
if(!document.getElementById("kidsCss2")){const st=document.createElement("style");st.id="kidsCss2";st.textContent=`
.kd .stage.mj{aspect-ratio:16/9;background-size:cover;background-position:center}
.kd .stage.mj img{position:absolute;inset:auto;bottom:4%;height:auto;object-fit:contain;filter:drop-shadow(0 3px 0 #16204825)}
.kd .stage.mj .scene{inset:0;bottom:0;width:100%;height:100%;object-fit:cover;filter:none}.kd .stage.mj .kl{left:-2%;width:40%}.kd .stage.mj .ks{left:22%;width:40%}.kd .stage.mj .jd{right:2%;width:34%;max-height:92%}
.kd .mchips{display:flex;gap:7px;overflow-x:auto;width:100%;padding:2px 2px 6px;scrollbar-width:none}.kd .mchips::-webkit-scrollbar{display:none}
.kd .mchips button{flex:none;font-family:inherit;font-weight:900;font-size:15px;border:2.5px solid var(--navy);border-radius:16px;padding:6px 12px;background:#fff;color:var(--navy);box-shadow:0 3px 0 var(--navy);cursor:pointer}
.kd .mchips button.on{background:#ffc928}
.kd .mtext{text-align:center;padding:12px 10px}
.kd .ml{border-radius:14px;padding:6px 8px;margin:3px 0;font-weight:800;font-size:19px;line-height:1.9;transition:background .2s,filter .2s;cursor:pointer}
.kd .ml.qr span{font-size:22px}.kd .ml.on{background:#fff2b3}
.kd .ml.du{background:#f4f8ff;border:2px solid #c9d3ea;text-align:center;margin:7px 0}.kd .ml.du small{display:block;font-size:14px;color:#1e8c6e;font-weight:900}
.kd .ml.du.on{background:#fff2b3}
.kd .mtext.hid .ml span{filter:blur(7px);opacity:.55}.kd .mtext.hid .ml.show span{filter:none;opacity:1}.kd .mtext.hid .ml:not(.show){background:#eef2f8}
.kd .mx{font-size:15px;font-weight:900;color:#7c4dff;margin:12px 0 2px}
`;document.head.appendChild(st)}

window.__kids={lesson,home,go:go1,ans,mj:k=>{mk=k;mHide=false;mDraw();try{B.parentElement.scrollTop=0}catch(e){}},mhide:()=>{mHide=!mHide;mDraw()},mgot,who:w=>{who=w;pre([1,2,3,4,5,6,7,8,9,10].map(i=>w+i));draw()}};
function fixHead(){const sc=document.getElementById("xmod"),h=sc&&sc.querySelector(":scope > .ghead"),t=document.getElementById("xmodT");if(t)t.style.fontSize="30px";if(sc&&h&&!sc.__st){sc.__st=1;sc.addEventListener("scroll",()=>h.classList.toggle("stuck",sc.scrollTop>6),{passive:true})}}
TOPS.section("kids",box=>{B=box;window.__kidsOn=1;hookBack();fixHead();pre(["j1","j2","w5","s6"]);home()});
})();
