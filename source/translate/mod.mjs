// استخراج/تركيب HTML اللعبة من modules/<game>.js
import fs from 'fs';
export function load(g){const f='/home/claude/tops-levels/modules/'+g+'.js',s=fs.readFileSync(f,'utf8');const a=s.indexOf('const HTML=')+11;let j=a+1;while(s[j]!=='"'){if(s[j]==='\\')j++;j++}j++;
 const lit=s.slice(a,j),html=JSON.parse(lit),esc=JSON.stringify(html)!==lit;return{f,html,save:(h,pre=x=>x,post=x=>x)=>fs.writeFileSync(f,pre(s.slice(0,a))+(esc?JSON.stringify(h).replace(/<\//g,'<\\/'):JSON.stringify(h))+post(s.slice(j)))}}
if(process.argv[2]){const m=load(process.argv[2]);fs.writeFileSync('/home/claude/w/'+process.argv[2]+'.html',m.html)}
