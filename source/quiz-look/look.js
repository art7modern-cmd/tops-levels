/* رقعة ١٧: شكل جديد لخانات ألعاب المعلومات (المصدر source/quiz-look) */
(function(){
 if(window.__qLook)return;window.__qLook=1;
 var G4=[["#5cc4ff","#1f7fe8"],["#b18cff","#7440e0"],["#ffc04d","#f5821f"],["#ff92bd","#e8478a"],["#4fdcc6","#109c92"],["#8fa2ff","#4357d6"],["#ffa184","#e65a3c"],["#8ddc5c","#3f9f34"]];
 var gl="inset 0 3px 0 #ffffff80,inset 0 -5px 0 #00000026",ink="text-shadow:0 2px 0 #16204899,0 0 3px #16204866;color:#fff",s="";
 G4.forEach(function(c,i){var g="background:linear-gradient("+c[0]+","+c[1]+")";
  s+="#g1list .stg:nth-child(8n+"+(i+1)+"),#g3list .stg:nth-child(8n+"+(i+1)+"),#g2cats .cat:nth-child(8n+"+(i+1)+"){"+g+"}"});
 [[0,"أ","A"],[1,"ب","B"],[2,"ج","C"],[3,"د","D"]].forEach(function(a){var c=G4[a[0]],n="#g1o:not(.tf) .opt:nth-child("+(a[0]+1)+")";
  s+=n+"{background:linear-gradient("+c[0]+","+c[1]+")}#g1o:not(.tf):not(.flags) .opt:nth-child("+(a[0]+1)+")::before{content:'"+a[1]+"';color:"+c[1]+"}[dir=ltr] #g1o:not(.tf):not(.flags) .opt:nth-child("+(a[0]+1)+")::before{content:'"+a[2]+"'}"});
 var L=":is(#g1list,#g3list) .stg";
 s+=L+"{border-width:3px;border-radius:28px;min-height:96px;padding:9px 12px;gap:13px;margin-bottom:14px;overflow:hidden;box-shadow:0 6px 0 var(--navy),"+gl+"}"
 +L+":active{transform:translateY(4px);box-shadow:0 2px 0 var(--navy),"+gl+"}"
 +L+"::after{content:'';position:absolute;width:150px;height:150px;border-radius:50%;background:#ffffff1f;inset-inline-end:-46px;top:-62px;pointer-events:none}"
 +L+" .si{width:70px;height:70px;flex:none;display:flex;align-items:center;justify-content:center;font-size:42px;line-height:1;border-radius:22px;background:linear-gradient(#fff,#e8f0ff);border:2.5px solid var(--navy);box-shadow:inset 0 -5px 0 #16204817}"
 +L+" .sn{position:absolute;z-index:1;top:3px;inset-inline-start:4px;width:30px;height:30px;font-size:17px;box-shadow:0 2px 0 var(--navy)}"
 +L+" b{font-size:22px;line-height:1.35;"+ink+"}"+L+" small{font-size:15px;color:#fff;text-shadow:0 1px 2px #162048aa}"
 +L+" .ss,#g2cats .cat small{display:flex;gap:1px;letter-spacing:0;position:relative;z-index:1;background:#16204847;border-radius:14px;padding:4px 7px;align-items:center}"
 +L+" .ss img{width:22px;display:block}"+L+".lock>*:not(.knew){filter:none;opacity:1}"+L+".lock{filter:saturate(.45) brightness(.86)}"+L+".lock .ss{font-size:22px}"
 +"#g2cats .cat{border-width:3px;border-radius:26px;padding:12px 8px 12px;display:flex;flex-direction:column;align-items:center;gap:5px;box-shadow:0 6px 0 var(--navy),"+gl+"}"
 +"#g2cats .cat:active{transform:translateY(4px);box-shadow:0 2px 0 var(--navy),"+gl+"}"
 +"#g2cats .cat span{width:74px;height:74px;display:flex;align-items:center;justify-content:center;font-size:44px;line-height:1;border-radius:24px;background:linear-gradient(#fff,#e8f0ff);border:2.5px solid var(--navy);box-shadow:inset 0 -5px 0 #16204817}"
 +"#g2cats .cat b{font-size:20px;"+ink+"}#g2cats .cat small img{width:20px;display:block}"
 +"#g2cats{gap:15px 12px}#g1o{gap:14px 12px}#g1o.flags .opt{padding:12px 4px 6px;min-height:92px}#g2path .node{width:78px;height:78px;border-width:3px;box-shadow:0 6px 0 var(--navy),"+gl+"}#g2path .node b{"+ink+"}#g2path .node small{display:flex;letter-spacing:0}#g2path .node small img{width:17px}"
 +"#g2path .node.now{background:linear-gradient(#ffe66e,#ffb01c)}#g2path .node.lock{background:linear-gradient(#dde2f2,#aab3d0)}"
 +"#g1o .opt{position:relative;border-width:3px;border-radius:22px;min-height:70px;"+ink+";box-shadow:0 6px 0 var(--navy),"+gl+"}#g1o .opt:active{transform:translateY(4px);box-shadow:0 2px 0 var(--navy),"+gl+"}"
 +"#g1o:not(.tf):not(.flags) .opt{display:flex;align-items:center;justify-content:center;gap:8px;padding:8px 9px;line-height:1.3}"
 +"#g1o:not(.tf):not(.flags) .opt::before{flex:none;width:30px;height:30px;line-height:30px;border-radius:50%;background:#fff;text-shadow:none;font-size:18px;text-align:center;margin-inline-end:auto}#g1o:not(.tf):not(.flags) .opt::after{content:'';margin-inline-start:auto}"
 +"#g1o.tf .opt[data-v='صح']{background:linear-gradient(#7fe08c,#28a84f)}#g1o.tf .opt[data-v='خطأ']{background:linear-gradient(#ff9488,#de3f33)}"
 +"#g1o .opt.ok:nth-child(n){background:linear-gradient(#7fe08c,#28a84f)}#g1o .opt.no:nth-child(n){background:linear-gradient(#ff9488,#de3f33);opacity:1!important}"
 +"#play .tile{border-width:3px;border-radius:16px;height:54px;background:linear-gradient(#ffe66e,#ffb924);box-shadow:0 5px 0 var(--navy),"+gl+"}#play .slot{border-width:3px;border-radius:14px}"
 +"#play .hb{border-width:3px;box-shadow:0 5px 0 var(--navy),inset 0 -4px 0 #16204814}#hCut{background:linear-gradient(#fff,#ffd6e6)}#hSkip{background:linear-gradient(#fff,#d3e8ff)}#hTime{background:linear-gradient(#fff,#ffeab0)}"
 +"#play .qcard{border-width:3px;box-shadow:0 6px 0 var(--navy),inset 0 -6px 0 #16204810;background:linear-gradient(#fff,#f1f6ff)}";
 var st=document.createElement("style");st.id="qLookCss";st.textContent=s;document.head.appendChild(st);
 /* النجوم صور بدل الرموز */
 function deco(){document.querySelectorAll("#g1list .ss,#g3list .ss,#g2cats .cat small,#g2path .node small").forEach(function(e){var t=e.textContent;if(!/[⭐☆]/.test(t))return;
  e.innerHTML=Array.from(t).filter(function(c){return c==="⭐"||c==="☆"}).map(function(c){return '<img src="star_'+(c==="⭐"?"on":"off")+'.webp" alt="">'}).join("")})}
 var g=window.go;window.go=function(id){var r=g.apply(this,arguments);if(/^g[123]$/.test(id))deco();return r};deco();
})();
