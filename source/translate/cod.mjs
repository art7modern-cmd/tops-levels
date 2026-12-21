import {parse} from 'acorn';import {full,fullAncestor} from 'acorn-walk';import fs from 'fs';
export const AR=/[\u0621-\u064a]/;
export const keys=new Map();const add=(k,w)=>{if(!keys.has(k))keys.set(k,w)};
export function transform(src,tag,base,skip=()=>false){
 const ast=parse(src,{ecmaVersion:'latest',locations:true});const T=[];
 fullAncestor(ast,(n,anc)=>{const p=anc[anc.length-2];const line=base+n.loc.start.line-1;if(skip(line))return;
  if(n.type==='Literal'&&typeof n.value==='string'&&AR.test(n.value)){
   if(n.value==='صح'||n.value==='خطأ')return;if(p.type==='BinaryExpression'&&/==/.test(p.operator)||p.type==='SwitchCase'||p.type==='Property'&&p.key===n||p.type==='MemberExpression')return;T.push(n)}
  if(n.type==='TemplateLiteral'&&n.quasis.some(q=>AR.test(q.value.cooked)))T.push(n)});
 T.sort((a,b)=>a.start-b.start||b.end-a.end);
 function emit(s,e){let out='',i=s;for(const n of T){if(n.start<i||n.end>e)continue;if(n.start>=e)break;out+=src.slice(i,n.start)+render(n);i=n.end}return out+src.slice(i,e)}
 function render(n){const w=tag+':'+(base+n.loc.start.line-1);
  if(n.type==='Literal'){add(n.value,w);return `tL(${JSON.stringify(n.value)})`}
  const tk=[];n.quasis.forEach((q,i)=>{for(const m of q.value.raw.matchAll(/\\u\{[^}]*\}|\\u....|\\x..|\\[\s\S]|<\/?(?:b|br|i|small|u)>|[\s\S]/gu))tk.push({r:m[0]});if(n.expressions[i])tk.push({x:emit(n.expressions[i].start,n.expressions[i].end)})});
  let out='`',seg=[],mode='t',qt=null;
  const raw=t=>t.x!==undefined?'${'+t.x+'}':t.r;
  const flush=()=>{let a=seg;seg=[];if(!a.some(t=>t.r&&AR.test(t.r)&&t.r.length<3)){out+=a.map(raw).join('');return}
   let pre='',post='';const edge=t=>t.r!==undefined?/^\s$|^\\n$/.test(t.r):/</.test(t.x);
   while(edge(a[0]))pre+=raw(a.shift());while(edge(a[a.length-1]))post=raw(a.pop())+post;
   let k='',args=[];for(const t of a){if(t.x!==undefined){k+='{'+args.length+'}';args.push(t.x)}else k+=t.r.length>1&&t.r[0]==='\\'?new Function('return `'+t.r+'`')():t.r}
   add(k,w);out+=pre+'${tL('+[JSON.stringify(k),...args].join(',')+')}'+post};
  for(let i=0;i<tk.length;i++){const t=tk[i];
   if(mode==='t'){if(t.r==='<'&&tk[i+1]&&tk[i+1].r&&/[a-zA-Z\/!]/.test(tk[i+1].r)){flush();out+='<';mode='tag'}else seg.push(t)}
   else{if(t.r==='>'&&!qt){flush();out+='>';mode='t'}else if(t.r==='"'||t.r==="'"||t.r==='`'){flush();out+=t.r;if(!qt)qt=t.r;else if(qt===t.r)qt=null}else seg.push(t)}}
  flush();return out+'`'}
 return emit(0,src.length)}
