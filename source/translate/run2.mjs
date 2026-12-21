import {transform,keys} from './cod.mjs';import fs from 'fs';
const S='/home/claude/w/orig/';
const html=fs.readFileSync(S+'index.html','utf8');const m=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)][3];const b0=m.index+8;
// بيانات الأسئلة والإيموجي والرسائل والوصفات تُستبدل كاملة (LD)، ومنطق الوحدات والمشتريات يبقى على العربي
const sk=l=>(l>=851&&l<=997)||(l>=1035&&l<=1121)||(l>=1262&&l<=1334)||(l>=1395&&l<=1400)||(l>=1535&&l<=1570);
const main=transform(m[1],'i',html.slice(0,m.index).split('\n').length,sk);
export const out={'index.html':html.slice(0,b0)+main+html.slice(b0+m[1].length)};
out['extra.js']=transform(fs.readFileSync(S+'extra.js','utf8'),'e',1,l=>l===179||l===181);
out['remote.js']=transform(fs.readFileSync(S+'remote.js','utf8'),'r',1);
export {keys};
