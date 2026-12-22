import fs from 'fs';
const D={en:{Q2:[],E3:{}},de:{Q2:[],E3:{}}};let c;
for(const l of['en','de']){for(const x of fs.readFileSync(`q_${l}.txt`,'utf8').split('\n')){if(!x)continue;if(x[0]==='#'){c=x.slice(1);continue}const[d,q,a,w,f]=x.split('|');D[l].Q2.push([c,+d,q,a,w.split(';'),...(f?[f]:[])])}}
for(const x of fs.readFileSync('isl.txt','utf8').split('\n')){if(!x)continue;const P=x.split('¦');['en','de'].forEach((l,i)=>{let[d,q,a,w,f]=(i?x[0]+'|':'')+P[i]?((i?x[0]+'|':'')+P[i]).split('|'):[];w=w.split(';');if(w.length!==3||new Set([a,...w]).size!==4)throw x;D[l].Q2.push(['isl',+d,q,a,w,...(f?[f]:[])])})}
const W=(s)=>{const[a,w]=s.split('|');return[a,w.split(';')]};
for(const x of fs.readFileSync('e.txt','utf8').split('\n')){if(!x)continue;const p=x.split('¦');if(x[0]==='#'){c=p[0].slice(1);D.en.E3[c]=[p[1],p[2],p[3],[]];D.de.E3[c]=[p[1],p[4],p[5],[]];continue}
 const[a,w]=W(p[2]),z=p[3].split('|'),E=[+p[0],p[1],a,w],G=[+p[0],p[1],z[0],z[1].split(';')];if(z[2]){E.push(z[2]);G.push(z[3])}D.en.E3[c][3].push(E);D.de.E3[c][3].push(G)}
for(const x of fs.readFileSync('prov.txt','utf8').split('\n')){if(!x)continue;const p=x.split('¦');if(x[0]==='#'){c=p[0].slice(1);D[c].E3.prov=[p[1],p[2],p[3],[]];continue}D[c].E3.prov[3].push([+p[0],p[1],p[2],p[3].split(';')])}
for(const l in D)for(const k in D[l].E3){const s=D[l].E3[k][3];for(const r of s)if(new Set([r[2],...r[3]]).size!==4||r.some(v=>v===undefined))throw l+k+r}
export default D;
if(process.argv[1].endsWith('data.mjs'))for(const l in D)console.log(l,D[l].Q2.length,Object.entries(D[l].E3).map(([k,v])=>k+v[3].length).join(' '));
