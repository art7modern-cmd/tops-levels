import fs from 'fs';
const src=fs.readFileSync('orig/index.html','utf8').split('\n').slice(1534,1580).join('\n');
const f=src.slice(0,src.indexOf('function shFmt'));
const all=JSON.parse(fs.readFileSync('rec_all.json'));
const shItems=new Function(f+';return shItems')();
const N={},U=new Set();for(const r of all)for(const it of shItems(r,1)){N[it.name]=(N[it.name]||0)+1;U.add(it.unit)}
console.log(Object.keys(N).length,[...U]);console.log(Object.keys(N).join(' ; '));
const T=new Set(fs.readFileSync('shn.txt','utf8').split('\n').map(l=>l.split('¦')[0]));console.log('ناقص',Object.keys(N).filter(k=>!T.has(k)),'ING حبة:');
for(const u of['ورقة','حبة','رغيف','عود','علبة','حزمة','شريحة'])console.log(u,[...new Set(all.flatMap(r=>r.ing.filter(g=>g[1]===u).map(g=>g[0]+' '+g[2])))].slice(0,60).join(' ; '));
