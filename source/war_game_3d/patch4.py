import re,json
s=open('tpl3.html').read()
def rep(a,b):
    global s
    assert a in s,a[:70]; s=s.replace(a,b,1)
for pat in ['-(st.air?26:0)','-(air?26:0)','+(p.air?26:0)','-(ST[best.t].air?26:0)','-(ST[e.t].air?26:0)']: s=s.replace(pat,'')
s=s.replace('Math.hypot(u.x-w.x,u.y-(ST[u.t].air?26:0)-w.y)','Math.hypot(u.x-w.x,u.y-(ST[u.t].air?70:0)-w.y)')
rep("FX.push({k:'smoke',x:u.x,y:u.y,vx:6,vy:-22","FX.push({k:'smoke',x:u.x,y:u.y,z:st.air?LIFT:4,vx:6,vy:-4")
a=s.index('const cam={'); b=s.index('// bases (red mirrors blue)')
s=s[:a]+'''const LIFT=42,DMAX=2.5;let K,hy,Dw,yTop;
const cam={x:600,y:1900,bw:Math.max(700,Math.min(1300,Math.max(innerWidth,innerHeight)*1.05)),shake:0};
function camK(){yTop=VH*.13;K=(VH-yTop)/(1-1/DMAX);hy=VH-K;Dw=cam.bw*.8}
function proj(wx,wy){const d=1+(cam.y-wy)/Dw;if(d<.45||d>DMAX+.2)return null;const s=VW/(cam.bw*d);return{x:VW/2+(wx-cam.x)*s,y:hy+K/d,s,sq:K*cam.bw/(VW*Dw*d),d}}
function unproj(sx,sy){camK();const d=sy<=hy+K/DMAX?DMAX:K/(sy-hy);return{x:cam.x+(sx-VW/2)/VW*cam.bw*d,y:cam.y-(d-1)*Dw}}
function clampCam(){cam.bw=Math.max(450,Math.min(3800,cam.bw));cam.x=Math.max(150,Math.min(WORLD-150,cam.x));cam.y=Math.max(450,Math.min(WORLD+350,cam.y))}
function look(x,y){camK();cam.x=x;cam.y=y+Dw*.55;clampCam()}
'''+s[b:]
rep("function onScreen(p){return p.x>cam.x-50&&p.y>cam.y-50&&p.x<cam.x+VW/cam.z+50&&p.y<cam.y+VH/cam.z+50}","function onScreen(p){camK();const q=proj(p.x,p.y);return q&&q.x>-60&&q.x<VW+60}")
a=s.index('const pts=new Map();'); b=s.index('function hitUnit(')
s=s[:a]+'''const pts=new Map();let drag=null,pinch=null;
const toWorld=(x,y)=>unproj(x,y);
function keepUnder(w0,sx,sy){for(let i=0;i<3;i++){const w=unproj(sx,sy);cam.x+=w0.x-w.x;cam.y+=w0.y-w.y}clampCam()}
cv.addEventListener('pointerdown',ev=>{cv.setPointerCapture(ev.pointerId);pts.set(ev.pointerId,{x:ev.clientX,y:ev.clientY});
 if(pts.size===1)drag={x:ev.clientX,y:ev.clientY,w0:unproj(ev.clientX,ev.clientY),moved:false};
 if(pts.size===2){const[a,b]=[...pts.values()];pinch={d:Math.hypot(a.x-b.x,a.y-b.y),bw:cam.bw,w0:unproj((a.x+b.x)/2,(a.y+b.y)/2)};drag=null}});
cv.addEventListener('pointermove',ev=>{if(!pts.has(ev.pointerId)||intro)return;pts.set(ev.pointerId,{x:ev.clientX,y:ev.clientY});
 if(pinch&&pts.size===2){const[a,b]=[...pts.values()];cam.bw=pinch.bw*pinch.d/Math.max(20,Math.hypot(a.x-b.x,a.y-b.y));clampCam();keepUnder(pinch.w0,(a.x+b.x)/2,(a.y+b.y)/2);return}
 if(drag){if(Math.hypot(ev.clientX-drag.x,ev.clientY-drag.y)>10)drag.moved=true;if(drag.moved)keepUnder(drag.w0,ev.clientX,ev.clientY)}});
function up(ev){pts.delete(ev.pointerId);if(pts.size<2)pinch=null;if(drag&&!drag.moved&&pts.size===0)tap(ev.clientX,ev.clientY);if(pts.size===0)drag=null}
cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',ev=>{pts.delete(ev.pointerId);drag=null;pinch=null});
cv.addEventListener('wheel',ev=>{if(intro)return;const w0=unproj(ev.clientX,ev.clientY);cam.bw*=ev.deltaY<0?.9:1.1;cam.bw=Math.min(2600,cam.bw);clampCam();keepUnder(w0,ev.clientX,ev.clientY)},{passive:true});
'''+s[b:]
rep("d<ST[u.t].sz*.5+24/cam.z","d<ST[u.t].sz*.55+26*cam.bw/VW")
rep("dist(w,BASE.r.hq)<120?HQE.r","dist(w,BASE.r.hq)<130?HQE.r")
a=s.index('// ---------- render ----------'); b=s.index('let last=performance.now()')
s=s[:a]+open('render4.js').read()+s[b:]
rep("for(const f of FX){f.t+=dt;if(f.vx!==undefined){f.x+=f.vx*dt;f.y+=f.vy*dt;if(f.k!=='smoke'){f.vx*=.9;f.vy*=.9}}}",
"for(const f of FX){f.t+=dt;if(f.vx!==undefined){if(f.k==='smoke'){f.x+=f.vx*dt;f.y+=f.vy*dt*.3;f.z=(f.z||0)+(f.rise===undefined?24:f.rise)*dt}else{f.x+=f.vx*dt;f.y+=f.vy*dt;f.vx*=.9;f.vy*=.9}}}")
rep("t:0,T:1.1,r:st.sz*.16,c:'#b59a72',a0:.35})","t:0,T:1.1,r:st.sz*.16,c:'#b59a72',a0:.35,rise:6})")
# projectile lifts
rep("P.push({sx:M.x,sy:M.y,tx,ty,e,dmg:st.dmg*m,s:u.s,kind:st.shot,t:0,T,air});","P.push({sx:M.x,sy:M.y,tx,ty,e,dmg:st.dmg*m,s:u.s,kind:st.shot,t:0,T,air,l0:st.air?LIFT:u.t==='tank'?6:4,l1:air?LIFT:5});")
rep("FX.push({k:'flash',x:M.x,y:M.y,t:0,T:st.shot==='b'?.05:.12,","FX.push({k:'flash',x:M.x,y:M.y,l:st.air?LIFT:6,t:0,T:st.shot==='b'?.05:.12,")
rep("P.push({sx,sy,tx:best.x,ty:best.y,e:best,dmg:9,s,kind:'b',t:0,T:bd/1600,air:ST[best.t].air});","P.push({sx,sy,tx:best.x,ty:best.y,e:best,dmg:9,s,kind:'b',t:0,T:bd/1600,air:ST[best.t].air,l0:30,l1:ST[best.t].air?LIFT:5});")
rep("FX.push({k:'smoke',x:p.sx+(p.tx-p.sx)*k,y:p.sy+(p.ty-p.sy)*k,vx:0,vy:0,t:0,T:.7,r:4,c:'#cfc8bc',a0:.5})","FX.push({k:'smoke',x:p.sx+(p.tx-p.sx)*k,y:p.sy+(p.ty-p.sy)*k,z:p.l0+(p.l1-p.l0)*k,vx:0,vy:0,t:0,T:.7,r:4,c:'#cfc8bc',a0:.5,rise:4})")
# campaign overlay
a=s.index('<div id="ov">'); b=s.index('<script>')
s=s[:a]+'''<div id="ov"><div class="box" id="camp"><h1>حرب توبس</h1><div class="sub">GENERALS OF TOPS · الحملة</div>
  <div class="mis" id="m1"><img src="map.jpg"><div><b>١ · جبهة النهر</b><span>هدّ قاعدة الجيش الأحمر ورا النهر</span></div><i>▶</i></div>
  <div class="mis lock"><div class="ph">🏔️</div><div><b>٢ · الجبال الشمالية</b><span>قريباً</span></div><i>🔒</i></div>
  <div class="mis lock"><div class="ph">🌊</div><div><b>٣ · الساحل</b><span>قريباً</span></div><i>🔒</i></div>
  <p class="hint">دوّر الموبايل بالعرض 📱↔️ · اسحب بإصبع وكبّر بإصبعين · اكبس على وحداتك، وعالأرض ليمشوا، أو على عدو ليهجموا.</p></div></div>
<div id="title"><div class="n">١</div><b>جبهة النهر</b><span>RIVER FRONT</span></div>
'''+s[b:]
rep("#msg{",'''.mis{display:flex;align-items:center;gap:10px;margin:8px 0;padding:8px;border:1px solid #b8892e;border-radius:12px;background:linear-gradient(90deg,#2d2317,#16100a);text-align:right;cursor:pointer}
  .mis img,.mis .ph{width:70px;height:52px;border-radius:8px;object-fit:cover;flex:none;display:flex;align-items:center;justify-content:center;font-size:26px;background:#0006}
  .mis b{display:block;color:#ffd35a;font-size:16px}.mis span{font-size:12px;opacity:.8}.mis i{margin-inline-start:auto;font-style:normal;color:#ffd35a;font-size:20px}
  .mis.lock{opacity:.5;cursor:default}.hint{font-size:12px!important;opacity:.8;margin-top:8px!important}
  #title{position:fixed;left:50%;top:38%;transform:translate(-50%,-50%) scale(.8);opacity:0;z-index:4;text-align:center;padding:12px 34px;border:1px solid #c89b3c;border-radius:14px;background:linear-gradient(#2a2117e6,#120d08e6);box-shadow:0 10px 40px #000;transition:all .5s;pointer-events:none}
  #title.on{opacity:1;transform:translate(-50%,-50%) scale(1)}
  #title .n{display:inline-block;background:#b8281a;color:#fff;border-radius:6px;padding:0 8px;font-weight:900;margin-bottom:4px}
  #title b{display:block;font-size:34px;background:linear-gradient(#fff2c0,#d9a33a);-webkit-background-clip:text;color:transparent}
  #title span{font-size:12px;letter-spacing:4px;color:#c89b3c}
  #msg{''')
rep("""document.getElementById('go').onclick=()=>{try{AC=new(window.AudioContext||window.webkitAudioContext)()}catch(e){}document.getElementById('ov').style.display='none';started=true;look(BASE.b.hq.x+420,BASE.b.hq.y-320)};
look(BASE.b.hq.x+420,BASE.b.hq.y-320);""","""let intro=null;
document.getElementById('m1').onclick=()=>{try{AC=new(window.AudioContext||window.webkitAudioContext)()}catch(e){}document.getElementById('ov').style.display='none';
 intro={t:0};const tt=document.getElementById('title');setTimeout(()=>tt.classList.add('on'),300);setTimeout(()=>tt.classList.remove('on'),2900)};
function stepIntro(dt){intro.t+=dt;const k=Math.min(1,intro.t/3.4),e=k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;
 const A={x:1024,y:2350,bw:3700},bw=1050;cam.bw=A.bw+(bw-A.bw)*e;camK();
 const bx=BASE.b.hq.x+430,by=BASE.b.hq.y-300+Dw*.55;cam.x=A.x+(bx-A.x)*e;cam.y=A.y+(by-A.y)*e;
 if(k>=1){intro=null;started=true;say('⚔️ المعركة بلّشت!')}}
cam.x=1024;cam.y=2350;cam.bw=3700;""")
rep("function loop(now){const dt=Math.min(.05,(now-last)/1000);last=now;","function loop(now){const dt=Math.min(.05,(now-last)/1000);last=now;if(intro)stepIntro(dt);")
s=s.replace("<title>حرب توبس – الستايل الجديد</title>","<title>حرب توبس – الكاميرا المايلة</title>")
assert 'cam.z' not in s, [m.start() for m in re.finditer('cam\\.z',s)]
open('tpl4.html','w').write(s)
info=json.load(open('site/info.json')); out=s.replace('__INFO__',json.dumps(info,separators=(',',':')))
open('site/index.html','w').write(out); open('/tmp/g4.js','w').write(re.search(r'<script>(.*)</script>',out,re.S).group(1))
print('ok')
