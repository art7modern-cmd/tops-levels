import {out,keys} from './run2.mjs';import fs from 'fs';import DATA from './data.mjs';
const M=JSON.parse(fs.readFileSync('M.json','utf8'));
const D='/home/claude/tops-levels/android/app/src/main/assets/';
for(const l of fs.readFileSync('stat.txt','utf8').split('\n')){if(!l.trim())continue;const [k,en,de]=l.split('¦');M[k]={en,de}}
fs.writeFileSync(D+'i18n.js','const I18N={\n'+Object.entries(M).map(([k,v])=>JSON.stringify(k)+':'+JSON.stringify(v)).join(',\n')+'};\n'+'/* أسئلة وإيموجي مخصّصة لكل لغة (مو ترجمة حرفية) */\nconst LANGDATA='+JSON.stringify(DATA).replace(/\],\[("|\d)/g,'],\n[$1')+';\n'+fs.readFileSync('i18n_core.js','utf8'));
const R=(f,a,b,all)=>{const c=out[f].split(a).length-1;if(!c||(!all&&c>1))throw new Error(c+'x '+f+': '+a);out[f]=out[f].split(a).join(b)};
const I='index.html';
if(process.env.SRC_ONLY!=='1'){
R(I,'<script>window.IMGP="";</script>','<script>applyLang(document.body);window.IMGP="";</script>');
{const m=out[I].match(/<meta charset="?utf-8"?>/i)[0];R(I,m,m+'<script src="i18n.js"></script>')}
R(I,'/يسبقك/.test(lg)','lg.includes(tL("يسبقك"))',1);
R(I,'${n?`<span class="cn">${n}</span>`:""}','${n?`<span class="cn">${tL(n)}</span>`:""}');
R(I,'<h2>${it[2]}</h2>','<h2>${tL(it[2])}</h2>');
R(I,'tiles:mkTiles(x.a)}','a:UP(x.a),tiles:mkTiles(UP(x.a))}');
R(I,'function maybeMsg(){','function maybeMsg(){if(!hasSec("msgs"))return;');
R(I,'function runLevel(rec){','function runLevel(rec,l){if(LANG!=="ar"&&!(l&&(l.langs||[]).includes(LANG)))return;/* levels.json: "langs":["en","de"] للألغاز المترجمة */');
R(I,`<div class="row" style="cursor:pointer" onclick="closeM();go('who')">`,`<div class="row" style="cursor:pointer" onclick="langAsk()">\${tL("اللغة")}<span>🌐</span></div>
  <div class="row" style="cursor:pointer" onclick="closeM();go('who')">`);
// ===== باب الترجمة الأونلاين =====
for(const [n,e] of [['Q2','\n];\n'],['E3','}'],['MSGS','\n];\n']]){const a=out[I].indexOf('const '+n+'=');if(a<0)throw n;const st=a+('const '+n+'=').length;let d=0,k=st;for(;k<out[I].length;k++){const c=out[I][k];if(c==='"'){k++;while(out[I][k]!=='"'){if(out[I][k]==='\\')k++;k++}}else if('[{'.includes(c))d++;else if(']}'.includes(c)&&--d===0)break}
 out[I]=out[I].slice(0,st)+'LD("'+n+'",'+out[I].slice(st,k+1)+')'+out[I].slice(k+1)}
R(I,'<script src="kitchen.js"></script>','<script src="kitchen.js"></script><script>window.RECIPES=LD("RECIPES",window.RECIPES)</script>');
R(I,'function addRecipe(r,blob){if(!r||!r.id)return;','function addRecipe(r,blob){if(!r||!r.id)return;if(LANG!=="ar"){const x=xL(r);if(!x)return;r=Object.assign({},r,x)}');
R(I,'tiles:mkTiles(r[3])}','a:UP(r[3]),tiles:mkTiles(UP(r[3]))}');R(I,'tiles:mkTiles(r[2])}','a:UP(r[2]),tiles:mkTiles(UP(r[2]))}');
R(I,'runLevel(r)})}catch','runLevel(r,l)})}catch');R(I,'runLevel(rec)}\n','runLevel(rec,l)}\n');
R(I,'q:E3[k][2].replace(tL("ما "),tL("اكتب اسم ")).replace("؟","")','q:LANG!=="ar"?tL("اكتب الجواب بالحروف"):E3[k][2].replace("ما ","اكتب اسم ").replace("؟","")');
R(I,'din:["🕌"','din:[LANG==="ar"?"🕌":"🎎"');R(I,'النسخة 11.0','النسخة 12.0');
// قسم «الإسلام» للأجنبي: لحاله، وما بيدخل بالأسئلة المخلوطة
R(I,'gen:["💡",tL("ثقافة عامة")]};','gen:["💡",tL("ثقافة عامة")]};\nif(LANG!=="ar")CATS.isl=["🕌",tL("الإسلام")];');
R(I,'filter(x=>PATH[s][1].includes(x.q[1]))','filter(x=>x.q[0]!=="isl"&&PATH[s][1].includes(x.q[1]))');
R(I,'<img class="logo" src="logo.webp" alt="ألغاز توبس">','<div class="logow" style="--lg:url(logo.webp)"><div class="lgd"><img class="logo" id="splogo" src="logo.webp" alt="ألغاز توبس"><i class="lgs"></i></div>'+[...Array(10)].map((_,i)=>'<i class="st" style="--a:'+(i*36+17)+'deg"></i>').join('')+'</div>');
R(I,'applyLang(document.body);window.IMGP','applyLang(document.body);if(LANG!=="ar"){const l=document.getElementById("splogo");l.src="logo_en.webp";l.closest(".logow").style.setProperty("--lg","url(logo_en.webp)")}window.IMGP');
{const n=out[I].split('<span class="tag">جديد!</span>').length-1;console.log('علامات جديد',n);out[I]=out[I].split('<span class="tag">جديد!</span>').join('')}
R(I,'loadLevels();loadRecipes();','if(!opts.lang){opts.lang=LANG;opts.langA=1;persist()}langFirst();aiSend("lang:"+LANG);\nloadLevels();loadRecipes();');
R('extra.js','M=M||{cur:"ل.س",','M=M||{cur:{ar:"ل.س",en:"$",de:"€"}[LANG]||"$",');
R('extra.js','${mFmt(n)} ${M.cur}</bdi>','${mFmt(n)} ${tL(M.cur)}</bdi>');
R('extra.js','<span>${M.cur}</span>','<span>${tL(M.cur)}</span>',1);
R('extra.js',`tap()">\${c}</button>\`).join("")}</div>`,`tap()">\${tL(c)}</button>\`).join("")}</div>`);
R('extra.js','M.dig==="ar"?"٬":","','M.dig==="ar"?"٬":LANG==="de"?".":","');
R('extra.js','toLocaleDateString(M.dig==="ar"','toLocaleDateString(LANG!=="ar"?{en:"en-GB",de:"de-DE"}[LANG]||LANG:M.dig==="ar"');
R('remote.js','const L=(CFG.soon||[]).filter(x=>x.state!=="hide")','const L=(CFG.soon||[]).filter(x=>x.state!=="hide"&&(LANG==="ar"||x.state!=="open"||xL(x)))');
R('remote.js','<b>${x.t}</b><small>${x.d||""}</small>','<b>${xT(x)}</b><small>${xT(x,"d")}</small>');
R('remote.js','`${x.e} ${x.t}`','`${x.e} ${xT(x)}`');
R('remote.js','CFG=c;localStorage.setItem("tops_cfg",JSON.stringify(c));','CFG=c;localStorage.setItem("tops_cfg",JSON.stringify(c));langSync(c);');
R('remote.js','const MODS={};','/* ترجمة عناوين الأقسام: من config.json مثل "en":{"t":"…","d":"…"} أو من i18n.js */\nconst xT=(x,k)=>{k=k||"t";const o=xL(x);return o&&o[k]||tL(x[k]||"")};\nwindow.TOPS=window.TOPS||{};window.TOPS.has=id=>LANG==="ar"||(CFG.soon||[]).some(x=>x.id===id&&xL(x));\nconst MODS={};');
R('remote.js','function maybeMsg(){const m=CFG.msg;if(!m||!m.id)return;','function maybeMsg(){let m=CFG.msg;if(!m||!m.id)return;if(LANG!=="ar"){if(!xL(m))return;m=Object.assign({},m,xL(m))}');
}
for(const f in out)fs.writeFileSync(D+f,out[f]);
fs.writeFileSync(D+'extra.css',(fs.existsSync('orig/extra.css')?'':fs.copyFileSync(D+'extra.css','orig/extra.css')||'')+fs.readFileSync('orig/extra.css','utf8').trimEnd()+'\n'+fs.readFileSync('logo.css','utf8')+fs.readFileSync('ltr.css','utf8'));

const miss=[...keys].filter(([k])=>!M[k]);console.log('بلا ترجمة:',miss.length,miss.filter(([,w])=>{const n=+w.slice(2);return w[0]!=='i'||n<1383||n>1600}).map(x=>x.join('@')));
if(process.env.MISS)fs.writeFileSync('miss.json',JSON.stringify(miss.map(([k])=>k),null,0));
