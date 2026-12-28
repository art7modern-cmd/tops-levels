/* رقعة ١٦: أسئلة ومراحل إضافية لألعاب المعلومات (modules/more.js، المصدر source/questions). لتحديثها: كبّر V */
(function(){
 if(window.__moreL||(window.LANG&&LANG!=="ar"))return;window.__moreL=1;
 var V=1,K="M:modules/more.js";
 (async function(){var o=null,js;try{o=await dbGet(K)}catch(e){}
  if(o&&o.v===V)js=o.js;
  else try{var r=await fetch(LV_BASE+"modules/more.js?v="+V,{cache:"no-store"});if(!r.ok)throw 0;js=await r.text();try{await dbPut(K,{v:V,js:js})}catch(e){}}catch(e){js=o&&o.js}
  if(js)try{new Function(js)()}catch(e){console.warn("more",e)}})();
})();
