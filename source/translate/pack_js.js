/* مطبخ + مكتبة للغات الأجنبية: يشتغل بعد تحميل التطبيق (PACK.js). لا يعمل بالعربي أبدًا */
(function(){
const D=PACK.data,DE=LANG==="de",dec=s=>DE?String(s).replace(".",","):String(s);
const P=(n,R)=>{let s=window[n].toString();for(const [a,b] of R){const t=s.replace(a,b);if(t===s)console.warn("pack: "+n+" "+a);s=t}window[n]=(0,eval)("("+s+")")};
/* أسماء الأقسام */
for(const k in KITCHEN_CATS)KITCHEN_CATS[k][0]=tL(KITCHEN_CATS[k][0]);
window.kTime=m=>{const h=Math.floor(m/60),r=m%60,H=DE?" Std.":" h",M=DE?" Min.":" min";return(h?h+H:"")+(h&&r?" ":"")+(r||!h?r+M:"")};
/* الكميات: نفس الأرقام تمامًا */
const CU=DE?["Tasse","Tassen"]:["cup","cups"],W={"كوب":CU,"م.ك":DE?["EL","EL"]:["tbsp","tbsp"],"م.ص":DE?["TL","TL"]:["tsp","tsp"],"فص":DE?["Zehe","Zehen"]:["clove","cloves"],"حزمة":DE?["Bund","Bund"]:["bunch","bunches"],"ربطة":DE?["Bund","Bund"]:["bunch","bunches"],"علبة":DE?["Dose","Dosen"]:["tin","tins"],"رأس":DE?["Knolle","Knollen"]:["head","heads"],"leaf":DE?["Blatt","Blätter"]:["leaf","leaves"],"شريحة":DE?["Scheibe","Scheiben"]:["",""]};
const un=(u,v)=>{const w=W[u];return w?w[v>1?1:0]:""};
window.kQty=(q,u,k)=>{if(!q)return"";let v=q*k;const b=x=>"<bdi>"+x+"</bdi>";
 if(u==="كغ"){v*=1000;u="غ"}
 if(u==="غ"){v=v<100?Math.round(v/5)*5:Math.round(v/10)*10;return v>=1000?b(dec(Math.round(v/10)/100))+" kg":b(v)+" g"}
 if(["حبة","فص","رغيف","عود","ورقة","حزمة","علبة","شريحة"].includes(u))v=Math.max(.5,Math.round(v*2)/2);
 else if(u==="م.ك"||u==="م.ص")v=v>=1?Math.round(v*2)/2:Math.max(.25,Math.round(v*4)/4);
 const U=un(u,v);return b(kFrac(v))+(U?" "+U:"")};
/* المشتريات: الحساب على المقادير العربية الأصلية (_a)، والاسم من القاموس */
const sh0=shItems;window.shItems=(r,k,sel)=>{if(!r._a)return r.ing.filter((g,i)=>!sel||sel.includes(i)).map(g=>({name:g[2],cat:"pantry"}));
 return sh0(Object.assign({},r,{ing:r._a}),k,sel).map(it=>Object.assign(it,it.name==="خس"&&it.unit==="ورقة"?{unit:"leaf"}:{},{name:D.SHN[it.name]||it.name}))};
window.shFmt=it=>{if(it.v==null)return"";const v=it.v;
 if(it.unit==="غ")return v>=1000?dec(Math.ceil(v/100)/10)+" kg":(v<100?Math.ceil(v/25)*25:Math.ceil(v/50)*50)+" g";
 if(it.unit==="مل"){const m=Math.ceil(v/50)*50;return m>=1000?dec(Math.ceil(m/250)/4)+(DE?" l":" litres"):m+" ml"}
 const n=Math.ceil(v*2)/2,U=un(it.unit,n);return kFrac(n)+(U?" "+U:"")};
P("kShopShare",[['join("، ")','join(", ")']]);
P("kDraw",[["(r.n+r.o+",'(r.n+" "+r.o+" "+'],['.join(" ")).includes(q)','.join(" ")).toLowerCase().includes(q.toLowerCase())']]);
/* بطاقة الوصفة كصورة: من اليسار لليمين */
P("kCardMake",[["kImg(KIMG._logo)","kImg(PACK.data.LOGO)"],['c.direction="rtl"','c.direction="ltr"'],[/c\.textAlign="right"/g,'c.textAlign="left"'],["R-168,","72,"],[/\bR-(\d+)/g,"60+$1"],[/,R,y/g,",60,y"],["c.drawImage(logo,70,","c.drawImage(logo,W-70-logo.width*s,"]]);
if(D.MAK)window.MAK_HTML=D.MAK;
try{if(window.curScr==="kitchen")kHome()}catch(e){}
})();
