// نظام اللغات داخل ألعاب الأونلاين: اللغة من التطبيق (window.parent.LANG)، والنسخ القديمة تبقى عربية
export const core=(M,css='')=>`<script>
const I18N=${JSON.stringify(M).replace(/</g,'\\u003c')};
const LANG=(()=>{try{const l=window.parent.LANG;return ["en","de"].includes(l)?l:"ar"}catch(e){return"ar"}})();
function tL(k,...a){const d=LANG==="ar"?null:I18N[k];let v=d?(d[LANG]||d.en):k;return a.length?v.replace(/\\{(\\d)\\}/g,(m,i)=>i in a?a[i]:m):v}
function applyLang(root){if(LANG==="ar")return;const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;
 while(n=w.nextNode()){const p=n.parentNode.nodeName;if(p==="SCRIPT"||p==="STYLE")continue;const s=n.nodeValue.trim();if(s&&I18N[s])n.nodeValue=n.nodeValue.replace(s,()=>tL(s))}
 root.querySelectorAll("[placeholder],[aria-label],[alt],[title]").forEach(e=>["placeholder","aria-label","alt","title"].forEach(a=>{const v=e.getAttribute(a);if(v&&I18N[v])e.setAttribute(a,tL(v))}))}
{const d=document.documentElement;d.lang=LANG;d.dir=LANG==="ar"?"rtl":"ltr"}
</script>${css?'<style>'+css+'</style>':''}`;
export const dict=s=>{const M={};for(const l of s.split('\n')){if(!l.trim())continue;const p=l.split('¦');if(p.length!==3)throw new Error('bad '+l);M[p[0]]={en:p[1],de:p[2]}}return M};
