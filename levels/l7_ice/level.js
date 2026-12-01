registerLevel({id:"ice",t:"مفتاح البلكونة",e:"🧊",lv:"متوسط",who:"teta",par:120,bg:"f6_bg",top:"rgb(240,224,196)",bot:"rgb(169,140,113)",
build(){const s=C.s;
 const teta=O(`<img id="tetai" src="${SRC("t_dark")}" style="height:100%;pointer-events:none">`,47,47,26,32);teta.style.zIndex=5;
 const note=O(IM("sticky"),79,52,11,6.5);note.style.zIndex=4;
 onTap(note,()=>{tap();ovl(`<h4>📝 ورقة على البراد</h4><div class="paperbox"><img class="pp" src="${SRC("sticky")}"><p style="inset:22% 12% 14% 12%">تيتا، خبّأتُ مفتاح البلكونة<br>في أبرد مكان في البيت ❄️<br>— سامي 😜</p></div>`)});
 const frz=O("",71,36,26,11);frz.style.zIndex=3;
 onTap(frz,()=>{tap();if(s.ice){say("الفريزر فيه ثلج فقط 🧊","teta");return}
  const o=ovl(`<h4>❄️ الفريزر</h4><p style="font-weight:600;margin-bottom:8px">مكعبات ثلج… وواحد منها غريب! 👀</p><div style="display:flex;gap:12px;justify-content:center;font-size:44px"><span>🧊</span><img id="iceI" src="${SRC("ice")}" class="fitem"><span>🧊</span></div>`);
  o.querySelector("#iceI").onclick=()=>{s.ice=1;o.remove();give("ice","ice","مكعب ثلج فيه مفتاح! 🧊🔑")}});
 const frg=O("",71,47.5,26,23);frg.style.zIndex=3;
 onTap(frg,()=>{tap();ovl(`<h4>🧊 البراد</h4><img src="${SRC("k_fridge")}" style="width:70%"><p style="font-weight:700;margin-top:6px">بيض وحليب وجبنة… لا مفتاح هنا.<br>هل يوجد مكان أبرد من البراد؟ 🤔</p>`)});
 const stove=O("",30,49.5,22,4);stove.style.zIndex=4;
 onTap(stove,()=>{if(useIt("ice")){s.melt=1;const st=O(`<img src="${SRC("ice")}" style="width:100%;height:100%;object-fit:contain;transition:transform 2.5s,opacity 2.5s">`,35,43,11,6);st.style.zIndex=6;
   say("وضعتَ الثلج على النار… لننتظر قليلًا 🔥","teta");setTimeout(()=>{const im=st.querySelector("img");im.style.transform="scale(.4)";im.style.opacity=.2},50);
   setTimeout(()=>{st.innerHTML=IM("f2_key");beep(900,.15,"sine");say("ذاب الثلج! ظهر المفتاح 🔑 خذه!","teta");onTap(st,d=>{d.remove();give("key","f2_key","مفتاح البلكونة 🔑")})},2700)}
  else say(s.ice?"اختر مكعب الثلج من الحقيبة أولًا 🧊":"هذا الغاز… يسخّن الأشياء 🔥","teta")});
 const bowl=O(IM("k_bowl"),2,46,13,7);onTap(bowl,d=>{shake(d);say("وعاء فارغ… ليس فيه مفتاح.","teta")});
 const flour=O(IM("k_flour"),20,13,9,6.5);onTap(flour,d=>{shake(d);say("كيس طحين على الرف… سامي لا يصل إلى هناك 😄","teta")});
 onTap(teta,()=>{if(useIt("key")){$("tetai").src=SRC("f2_teta");say("وجدتَه! الآن أسقي ورودي في البلكونة 🌹 شكرًا يا ذكي!","teta");caseWin("وجدتَ المفتاح المجمّد وذوّبته على النار!")}
  else if(C.inv.find(x=>x.k==="ice"))say("المفتاح داخل الثلج! كيف نذوّبه؟ 🤔🔥","teta");
  else say("أين خبّأ سامي مفتاح البلكونة؟ اقرأ الورقة على البراد 📝","teta")});
 say("سامي خبّأ مفتاح البلكونة! 😤 ساعدني أجده.","teta")},
hint(){const s=C.s;if(!s.ice)return"«أبرد مكان في البيت»… ليس البراد، بل فوقه! ❄️ اكبس على الفريزر.";if(!s.melt)return"المفتاح داخل الثلج… اختر الثلج من الحقيبة ثم اكبس على الغاز 🔥";return"خذ المفتاح وأعطِه لتيتا 🔑";}});
