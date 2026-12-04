/* رقعة ١: إضافة صور للخزنة كانت تقفلها (فتح المعرض = خروج من التطبيق) */
(function(){
 if(!window.MAK_HTML||MAK_HTML.indexOf("__pick")>-1)return;
 var h=MAK_HTML;
 h=h.replace('if(document.hidden&&vault){','if(document.hidden&&vault&&!window.__pick){');
 h=h.replace('function pickPhoto(cb){','function pickPhoto(cb){window.__pick=1;clearTimeout(window.__pickT);window.__pickT=setTimeout(function(){window.__pick=0},120000);addEventListener("focus",function(){setTimeout(function(){window.__pick=0},2000)},{once:true});');
 h=h.replace('f.onchange=()=>{','f.onchange=()=>{setTimeout(()=>{window.__pick=0},1500);');
 window.MAK_HTML=h;
 try{makUid=null;var f=document.getElementById("makF");if(f&&f.srcdoc&&window.curScr!=="mak")f.removeAttribute("srcdoc")}catch(e){}
})();

/* رقعة ٢: إيميل التواصل الصحيح Topsworld.dev@gmail.com */
(function(){
 if(window.__mailFix||typeof openUrl!=="function")return;window.__mailFix=1;
 var o=openUrl;window.openUrl=function(u){return o(String(u).replace(/Tops\.Dev\.Apps@gmail\.com/i,"Topsworld.dev@gmail.com"))};
})();
