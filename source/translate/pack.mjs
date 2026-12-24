// يبني حزم اللغات الأونلاين lang/en.json و lang/de.json (رسائل + مطبخ + مكتبة) ويحط الترجمات داخل recipes.json
import fs from 'fs';
const R='/home/claude/tops-levels/',T=f=>fs.readFileSync(f,'utf8'),J=f=>JSON.parse(T(f)),lines=f=>T(f).split('\n').filter(l=>l.trim());
const miss=J('miss.json'),tr=J('rec_tr.json'),all=J('rec_all.json'),mak=fs.existsSync('mak_en.html');
const n=s=>s.replace(/\\n/g,'\n')
const rj=J(R+'recipes.json'),onl=new Set(rj.recipes.map(r=>r.id));const LV={en:{'سهلة':'Easy','متوسطة':'Medium'},de:{'سهلة':'Einfach','متوسطة':'Mittel'}};
const V=+process.argv[2]||1;
['en','de'].forEach((l,i)=>{const t={};
 for(const x of T('kui.txt').split('\n')){if(!x)continue;const p=x.split('|');if(p.length!==3)throw x;t[/^\d+$/.test(p[0])?miss[+p[0]]:p[0]]=n(p[i+1])}
 const loc=r=>{const x=tr[l][r.id];return{n:x.n,o:x.o,l:LV[l][r.l],ing:r.ing.map((g,j)=>[g[0],g[1],x.ing[j]]),st:r.st.map((s,j)=>[x.st[j],...s.slice(1)]),tip:x.tip,_a:r.ing}};
 const MSGS=lines('msgs.txt').map(x=>{const p=x.split('¦');return p.length===6?[p[0],p[1],p[2+i],p[4+i]]:[p[0],p[1],p[2+i]]});
 const SHN={};for(const x of lines('shn.txt')){const p=x.split('¦');SHN[p[0]]=p[i+1]}
 const data={MSGS,RECIPES:all.filter(r=>!onl.has(r.id)).map(r=>({...r,...loc(r)})),SHN,LOGO:T('logo_s.txt')};if(mak)data.MAK=T(`mak_${l}.html`);
 fs.mkdirSync(R+'lang',{recursive:true});fs.writeFileSync(R+`lang/${l}.json`,JSON.stringify({t,data,show:['msgs','kitchen',...(mak?['mak']:[])],css:T('pack.css').trim(),js:T('pack_js.js')}));
 for(const r of rj.recipes)r[l]=loc(all.find(x=>x.id===r.id));
});
for(const r of rj.recipes)if(!r._tr){r.v=typeof r.v==='number'?r.v+1:String(r.v)+'t';r._tr=1}
fs.writeFileSync(R+'recipes.json',JSON.stringify(rj,null,1));
if(process.argv[2])fs.writeFileSync(R+'config.json',T(R+'config.json').replace(/("p": "lang\/(?:en|de)\.json", "v": )\d+/g,'$1'+V));
