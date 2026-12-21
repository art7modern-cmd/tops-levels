// ---------- render (tilted 3D camera) ----------
function T(wx,wy,lift){const p=proj(wx,wy);if(!p||p.x<-250||p.x>VW+250)return null;g.setTransform(DPR*p.s,0,0,DPR*p.s*p.sq,DPR*p.x,DPR*(p.y-(lift||0)*p.s));return p}
function spr(key,x,y,rot,w,h,alpha,shadow,lift,sx=0,sy=0){const im=IMG[key];if(!im||!im.complete)return;
 if(shadow&&SH[key]){const o=shadow===2?[22,26]:[7,9];if(T(x+o[0],y+o[1],0)){g.rotate(rot);g.globalAlpha=shadow===2?.3:.4;g.drawImage(SH[key],-w/2+sx,-h/2+sy,w,h);g.globalAlpha=1}}
 if(alpha===0)return;if(!T(x,y,lift))return;g.rotate(rot);g.globalAlpha=alpha===undefined?1:alpha;g.drawImage(im,-w/2+sx,-h/2+sy,w,h);g.globalAlpha=1}
function screenT(){g.setTransform(DPR,0,0,DPR,0,0)}
function drawUnit(u,now){const st=ST[u.t],key=u.s+u.t,tc=u.s==='b'?'#3d8bff':'#ff4a3a';
 if(T(u.x,u.y,0)){g.globalAlpha=sel.has(u)?.9:.3;g.strokeStyle=sel.has(u)?'#7dff8a':tc;g.lineWidth=sel.has(u)?3.5:3;g.beginPath();g.ellipse(0,2,st.sz*.48,st.sz*.38,0,0,7);g.stroke();g.globalAlpha=1}
 let lift=0;
 if(u.t==='tank'){const h=wsz('hull'),t=wsz('tur'),rc=(u.recoil||0)*6;spr(u.s+'hull',u.x,u.y,u.rot,h.w,h.h,1,1,0);
  if(T(u.x+5,u.y+7,0)&&SH[u.s+'tur']){g.rotate(u.tur);g.globalAlpha=.35;g.drawImage(SH[u.s+'tur'],-t.w/2,-t.h*INFO.tur_piv+rc,t.w,t.h);g.globalAlpha=1}
  if(T(u.x,u.y,3)&&IMG[u.s+'tur'].complete){g.rotate(u.tur);g.drawImage(IMG[u.s+'tur'],-t.w/2,-t.h*INFO.tur_piv+rc,t.w,t.h)}}
 else if(u.t==='heli'){const b=wsz('heli'),r=wsz('rotor');lift=LIFT+Math.sin(u.bob*2.6)*4;spr(key,u.x,u.y,u.rot,b.w,b.h,0,2,0);
  spr(key,u.x,u.y,u.rot,b.w,b.h,1,0,lift);const rk=1.35,ox=Math.sin(u.rot)*b.h*.085,oy=-Math.cos(u.rot)*b.h*.085;
  for(let i=0;i<3;i++)spr(u.s+'rotor',u.x+ox,u.y+oy,now/28+i*.22,r.w*rk,r.h*rk,i?.25:.55,0,lift+2)}
 else{const s=wsz(u.t),wob=(u.moving&&(u.t==='inf'||u.t==='rkt'))?Math.sin(u.bob*16)*.12:0,rc=(u.recoil||0)*5;
  spr(key,u.x-Math.sin(u.rot)*rc,u.y+Math.cos(u.rot)*rc,u.rot+wob,s.w,s.h,1,1,0)}
 if(u.hp<st.hp||sel.has(u)){const p=proj(u.x,u.y);if(p){screenT();const w=Math.max(18,st.sz*.6*p.s),y=p.y-st.sz*.5*p.s*p.sq-lift*p.s-10;
  g.fillStyle='#000b';g.fillRect(p.x-w/2-1,y-1,w+2,6);g.fillStyle=u.hp>st.hp*.5?(u.s==='b'?'#4aa3ff':'#ff4a3a'):'#ffb02e';g.fillRect(p.x-w/2,y,w*u.hp/st.hp,4)}}}
function render(now){camK();screenT();
 const sh=cam.shake,cx0=cam.x,cy0=cam.y;cam.x+=(Math.random()-.5)*sh*cam.bw/VW;cam.y+=(Math.random()-.5)*sh*cam.bw/VW;
 // sky + horizon
 let gr=g.createLinearGradient(0,0,0,yTop+4);gr.addColorStop(0,'#141a26');gr.addColorStop(.55,'#7a5a3e');gr.addColorStop(1,'#e2b47a');g.fillStyle=gr;g.fillRect(0,0,VW,yTop+4);
 g.fillStyle='#3b3122';g.fillRect(0,yTop,VW,VH-yTop);
 // ground in perspective strips
 if(MAP.complete){const stp=3;for(let y=yTop;y<VH;y+=stp){const d1=K/(y-hy),d2=K/(y+stp-hy),wy1=cam.y-(d1-1)*Dw,wy2=cam.y-(d2-1)*Dw,ww=cam.bw*(d1+d2)/2;
  let sx=cam.x-ww/2,sw=ww,dx=0,dw=VW,sy=wy1,shh=wy2-wy1;if(shh<=0)continue;
  if(sx<0){const c=-sx;dx=c/ww*VW;dw-=dx;sw-=c;sx=0}if(sx+sw>WORLD){const c=sx+sw-WORLD;dw-=c/ww*VW;sw-=c}if(sw<=1)continue;
  if(sy<0){if(sy+shh<=0)continue;shh+=sy;sy=0}if(sy+shh>WORLD){shh=WORLD-sy;if(shh<=0)continue}
  g.drawImage(MAP,sx,sy,sw,shh,dx,y,dw,stp+.7)}}
 // decals
 for(const d of DEC){const s=wsz(d.k),k=d.s||1;spr(d.k,d.x,d.y,d.rot,s.w*k,s.h*k,d.k==='crater'?Math.max(0,.85-d.t/60):1,0,0)}
 // buildings (far first)
 const blds=[];for(const s of'br')for(const k of['oil','pad','bar','fac','hq'])blds.push([s,k]);blds.sort((a,b)=>BASE[a[0]][a[1]].y-BASE[b[0]][b[1]].y);
 for(const[s,k]of blds){const b=BASE[s][k],z=wsz(k);if(k==='hq'&&hq[s]<=0){spr('crater',b.x,b.y,0,210,210,1,0,0);continue}spr(s+k,b.x,b.y,b.rot,z.w,z.h,1,1,0)}
 for(const s of'br'){const B=BASE[s];if(hq[s]>0&&hq[s]<HQMAX*.5&&Math.random()<.3)FX.push({k:'smoke',x:B.hq.x+(Math.random()-.5)*120,y:B.hq.y+(Math.random()-.5)*120,z:10,vx:8,vy:0,t:0,T:2.2,r:22,c:'#2b2824',a0:.45,rise:40})}
 for(const p of pings){const k=p.t/.6;if(T(p.x,p.y,0)){g.strokeStyle=p.c;g.globalAlpha=1-k;g.lineWidth=4;g.beginPath();g.ellipse(0,0,10+34*k,10+34*k,0,0,7);g.stroke();g.globalAlpha=1}}
 const order=U.filter(u=>u.hp>0).sort((a,b)=>a.y-b.y);
 for(const u of order)if(!ST[u.t].air)drawUnit(u,now);
 // projectiles (screen space)
 for(const p of P){const k=p.t/p.T;screenT();
  if(p.kind==='a'){const x=p.sx+(p.tx-p.sx)*k,y=p.sy+(p.ty-p.sy)*k,hgt=Math.sin(Math.PI*k)*240;const a=proj(x,y);if(!a)continue;
   g.fillStyle='#0006';g.beginPath();g.ellipse(a.x,a.y,5*a.s,4*a.s*a.sq,0,0,7);g.fill();g.fillStyle='#ffdb8a';g.beginPath();g.arc(a.x,a.y-hgt*a.s,Math.max(2,6*a.s),0,7);g.fill()}
  else{const l={b:.08,m:.1,s:.16,r:.1}[p.kind];const k0=Math.max(0,k-l),L0=p.l0+(p.l1-p.l0)*k0,L1=p.l0+(p.l1-p.l0)*k;
   const a=proj(p.sx+(p.tx-p.sx)*k0,p.sy+(p.ty-p.sy)*k0),b=proj(p.sx+(p.tx-p.sx)*k,p.sy+(p.ty-p.sy)*k);if(!a||!b)continue;
   g.strokeStyle={b:'#ffe9a0',m:'#ffd27a',s:'#fff1c2',r:'#ffffff'}[p.kind];g.lineWidth=Math.max(1.5,{b:2,m:3,s:4.5,r:4}[p.kind]*b.s);g.beginPath();g.moveTo(a.x,a.y-L0*a.s);g.lineTo(b.x,b.y-L1*b.s);g.stroke()}}
 for(const u of order)if(ST[u.t].air)drawUnit(u,now);
 // fx
 for(const f of FX){const k=f.t/f.T;
  if(f.k==='smoke'){if(T(f.x,f.y,f.z||0)){g.globalAlpha=(f.a0||.55)*(1-k);g.fillStyle=f.c;g.beginPath();g.ellipse(0,0,f.r*(1+k*1.8),f.r*(1+k*1.8)/Math.max(.35,proj(f.x,f.y).sq),0,0,7);g.fill()}}
  else if(f.k==='debris'){if(T(f.x,f.y,Math.sin(Math.PI*k)*50)){g.globalAlpha=1-k;g.fillStyle='#1d1a16';g.fillRect(-2.5,-2.5,5,5)}}}
 g.globalAlpha=1;g.globalCompositeOperation='lighter';
 for(const f of FX){const k=f.t/f.T;
  if(f.k==='flash'){if(T(f.x,f.y,f.l||0)){g.globalAlpha=1-k;const r=f.r,gr=g.createRadialGradient(0,0,0,0,0,r);gr.addColorStop(0,'#fff8d0');gr.addColorStop(.4,'#ffb43a');gr.addColorStop(1,'#ff6a0000');g.fillStyle=gr;g.beginPath();g.arc(0,0,r,0,7);g.fill()}}
  else if(f.k==='fire'){if(T(f.x,f.y,(f.z||0)+k*20)){g.globalAlpha=1-k;g.fillStyle=k<.3?'#ffe7a0':k<.6?'#ff9a2a':'#c8401a';g.beginPath();g.arc(0,0,f.r*(1-k*.4),0,7);g.fill()}}
  else if(f.k==='blast'){if(T(f.x,f.y,10)){g.globalAlpha=(1-k)*.9;const r=f.r*(.6+k),gr=g.createRadialGradient(0,0,0,0,0,r);gr.addColorStop(0,'#ffffff');gr.addColorStop(.3,'#ffd36a');gr.addColorStop(1,'#ff550000');g.fillStyle=gr;g.beginPath();g.arc(0,0,r,0,7);g.fill()}}}
 for(const d of DEC)if(d.fire&&d.t<d.fire){const p=proj(d.x,d.y);if(!p)continue;screenT();g.globalAlpha=.75*(1-d.t/d.fire);
  for(let i=0;i<3;i++){const fx=p.x+Math.sin(now/90+i*2)*8*p.s,fy=p.y-(8+Math.abs(Math.sin(now/70+i))*14)*p.s;g.fillStyle=i?'#ff8a2a':'#ffd36a';g.beginPath();g.arc(fx,fy,(7+i*3)*p.s,0,7);g.fill()}}
 g.globalCompositeOperation='source-over';g.globalAlpha=1;
 for(const f of FX)if(f.k==='ring'){const k=f.t/f.T;if(T(f.x,f.y,0)){g.globalAlpha=(1-k)*.6;g.strokeStyle='#fff3d0';g.lineWidth=3;g.beginPath();g.arc(0,0,f.r*k,0,7);g.stroke()}}g.globalAlpha=1;
 // atmosphere: haze on the far ground + vignette
 screenT();gr=g.createLinearGradient(0,yTop,0,yTop+(VH-yTop)*.5);gr.addColorStop(0,'rgba(226,186,130,.75)');gr.addColorStop(.35,'rgba(226,186,130,.25)');gr.addColorStop(1,'rgba(226,186,130,0)');g.fillStyle=gr;g.fillRect(0,yTop-2,VW,(VH-yTop)*.5);
 gr=g.createRadialGradient(VW/2,VH*.55,Math.min(VW,VH)*.4,VW/2,VH*.55,Math.max(VW,VH)*.8);gr.addColorStop(0,'rgba(0,0,0,0)');gr.addColorStop(1,'rgba(0,0,0,.45)');g.fillStyle=gr;g.fillRect(0,0,VW,VH);
 cam.x=cx0;cam.y=cy0;
 // minimap
 mg.setTransform(1,0,0,1,0,0);mg.clearRect(0,0,236,236);if(MAP.complete)mg.drawImage(MAP,0,0,236,236);const s=236/WORLD;
 for(const sd of'br')if(hq[sd]>0){mg.fillStyle=sd==='b'?'#2a7bff':'#ff3a2a';mg.fillRect(BASE[sd].hq.x*s-10,BASE[sd].hq.y*s-10,20,20)}
 for(const u of U)if(u.hp>0){mg.fillStyle=u.s==='b'?'#9fd6ff':'#ff9a8a';mg.fillRect(u.x*s-3,u.y*s-3,6,6)}
 const c=[unproj(0,yTop+1),unproj(VW,yTop+1),unproj(VW,VH),unproj(0,VH)];mg.strokeStyle='#ffd35a';mg.lineWidth=2;mg.beginPath();c.forEach((q,i)=>i?mg.lineTo(q.x*s,q.y*s):mg.moveTo(q.x*s,q.y*s));mg.closePath();mg.stroke()}
