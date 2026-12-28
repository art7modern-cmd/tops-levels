/* أسئلة إضافية لألعاب المعلومات (عربي). مولّد من source/questions/build.py: لا تعدّل هون */
(function(){
 if(window.__moreQ||(window.LANG&&LANG!=="ar"))return;
 try{if(!Array.isArray(Q2)||!E3||!STG||!PATH)return}catch(e){return}
 window.__moreQ=1;
 var D=/*DATA*/null;
 var T=/[\u064b-\u0652]/,N0=STG.length-1; /* آخر وحدة «الخرائط قريبًا» */
 /* سؤال وجواب: منزيد بالآخر بس، لأن التطبيق بيحفظ رقم السؤال */
 var had={};Q2.forEach(function(q){had[q[2]]=1});
 D.q.forEach(function(q){if(!had[q[2]])Q2.push(q)});
 [["محترف",[2,3]],["عبقري",[3]],["بطل",[3]],["أسطورة",[3]]].forEach(function(r){for(var i=0;i<3;i++)PATH.push(r)});
 /* الإيموجي */
 Object.keys(D.e).forEach(function(k){if(E3[k])D.e[k].forEach(function(r){E3[k][3].push(r)})});
 E3.word=["🧩","كلمات مركّبة","ما الكلمة؟",D.e.word];E3.sport=["⚽","رياضات","ما هذه الرياضة؟",D.e.sport];G3ORD.push("word","sport");
 /* خمّن البلد: مراحل جديدة قبل «الخرائط» */
 var NEW=[["🌙","أعلام العرب","هل تعرفها كلها؟",12,"arab"],["🌐","أعلام العالم","دول من كل القارات",12,"world"],["🏙️","عواصم أكثر","هل تعرف عاصمة هذا البلد؟",14,"cap"],["🧐","أعلام للخبراء","للأذكياء فقط!",12,"expert"]];
 STG.splice.apply(STG,[N0,0].concat(NEW));
 var g1M=g1Make,g2M=g2Make,g3M=g3Make,dG1=drawG1,dG2=drawG2,qE=quizEnd,go0=window.go;
 var word=function(a){return !/[\s0-9]/.test(a)&&!T.test(a)&&Array.from(a).length<=8};
 window.g1Make=function(s){
  if(!(s>=N0&&STG[s]&&STG[s][4]))return g1M(s);
  var k=STG[s][4],L=D.f[k]||D.c,cap=k==="cap",ty=shuf(["c","c","c","f","f","f","w","w","t","t"]).concat(["c","c","c"]),p=players[cur],h=p.sf=p.sf||{},seen=h[k]||[];
  var nk=function(c){return cap?c[0]:c[1]},P=shuf(L.filter(function(c){return seen.indexOf(nk(c))<0})).concat(shuf(L.filter(function(c){return seen.indexOf(nk(c))>=0}))).slice(0,13);
  h[k]=seen.concat(P.slice(0,10).map(nk)).slice(-(L.length-13>0?L.length-13:0)||L.length);
  return P.map(function(c,i){var f=cap?c[0]:c[1],nm=cap?c[1]:c[0],a=cap?c[2]:nm,t=cap?c[4]:c[2],y=ty[i];if(y==="w"&&!word(a))y="c";
   var O=L.filter(function(x){return x!==c}),dn=cap?shuf(c[3]):shuf(O).map(function(x){return x[0]}),df=shuf(O).slice(0,3).map(function(x){return cap?x[0]:x[1]}),q;
   if(y==="c")q={q:cap?"ما عاصمة "+nm+"؟":"ما اسم هذا البلد؟",o:shuf([a].concat(dn.slice(0,3)))};
   else if(y==="f")q={q:cap?"«"+a+"» عاصمة أي بلد؟":"أين علم "+nm+"؟",a:f,o:shuf([f].concat(df)),hide:1,rev:"علم "+nm+" هو "+f};
   else if(y==="t"){var yes=Math.random()<.5,sh=yes?a:dn[0];q={q:cap?"عاصمة "+nm+" هي «"+sh+"»؟":"هل هذا علم «"+sh+"»؟",a:yes?"صح":"خطأ",o:["صح","خطأ"],why:cap?"عاصمة "+nm+" هي "+a:"هذا علم "+nm}}
   else q={q:cap?"اكتب عاصمة "+nm:"اكتب اسم هذا البلد",tiles:mkTiles(a)};
   return Object.assign({big:f,a:a,t:t,ty:y,T:TY[y]+(cap?2:0)},q)})};
 /* ذاكرة أطول: ما بيرجع السؤال لحد ما تخلص الأسئلة الجديدة */
 function long(key,lk,max,fn){return function(s){var p=players[cur],a=p[key]||[],b=(p[lk]||[]).filter(function(x){return a.indexOf(x)<0}).concat(a).slice(-max);p[lk]=b;p[key]=b;try{return fn(s)}finally{p[key]=a}}}
 window.g2Make=long("seen","seenL",420,g2M);window.g3Make=long("seen3","seen3L",200,g3M);
 window.drawG1=function(){$("g1list").innerHTML=STG.map(function(s,i){var map=i===STG.length-1,open=!map&&(i===0||starsOf("g1:"+(i-1))>0),n=starsOf("g1:"+i);
  return '<div class="stg card '+(open?"":"lock")+'" onclick="'+(open?"startStage('g1',"+i+")":"tap();toast('"+(map?"الخرائط قريبًا! 🗺️":"اجمع نجمة في المرحلة السابقة لتفتحها 🔒")+"')")+'"><div class="sn">'+AR(i+1)+'</div><div class="si">'+s[0]+'</div><div style="flex:1"><b>'+s[1]+'</b><small>'+s[2]+'</small></div><div class="ss">'+(map?"🔒":starTxt(n))+'</div></div>'}).join("")};
 window.drawG2=function(){dG2();var h="";for(var r=0;r<PATH.length/3;r++){h+='<div class="lvlname">'+PATH[r*3][0]+'</div><div class="prow">';for(var k=0;k<3;k++){var i=r*3+k,open=i===0||starsOf("g2:"+(i-1))>0,n=starsOf("g2:"+i);
   h+='<div class="node '+(open?"":"lock")+' '+(open&&!n?"now":"")+'" onclick="'+(open?"startStage('g2',"+i+")":"tap();toast('اجمع نجمة في المرحلة السابقة 🔒')")+'"><b>'+(open?AR(i+1):"🔒")+'</b><small>'+(open?starTxt(n):"")+'</small></div>'}h+="</div>"}$("g2path").innerHTML=h};
 window.quizEnd=function(){qE();var n=G.ok>=5,last=G.game==="g1"?STG.length-2:PATH.length-1;if(typeof G.s==="number")$("g1next").style.display=n&&G.s<last?"":"none"};
 function bars(){try{var w=function(id,k,m){var a=0;k.forEach(function(x){a+=starsOf(x)});$(id).style.width=Math.min(100,a/m*100)+"%"};
  w("g1bar",STG.slice(0,-1).map(function(_,i){return"g1:"+i}),(STG.length-1)*3);w("g2bar",PATH.map(function(_,i){return"g2:"+i}),PATH.length*3);w("g3bar",G3ORD.map(function(k){return"g3:"+k}),G3ORD.length*3)}catch(e){}}
 window.go=function(id){var r=go0.apply(this,arguments);if(id==="home")bars();return r};
 /* ألعاب سريعة: وصّل الصح وأوجد المختلف */
 try{D.m.forEach(function(x){MATCH.push(x)});var gm=GPLAY.match;GPLAY.match=function(A){for(var i=MATCH.length-1;i>0;i--){var j=Math.random()*(i+1)|0,t=MATCH[i];MATCH[i]=MATCH[j];MATCH[j]=t}return gm(A)}}catch(e){}
 try{var L=window.curScr;if(L==="g1")drawG1();if(L==="g2")drawG2();if(L==="g3")drawG3();if(L==="home")bars()}catch(e){}
})();
