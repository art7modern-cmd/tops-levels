// ================= 3D (three.js) =================
const LIFT=70;
const cv=document.getElementById('cv'),hud=document.getElementById('hud2'),hg=hud.getContext('2d');let VW=innerWidth,VH=innerHeight;const DPR=Math.min(2,devicePixelRatio||1);
const R=new THREE.WebGLRenderer({canvas:cv,antialias:true,powerPreference:'high-performance'});R.setPixelRatio(DPR);
R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.outputColorSpace=THREE.SRGBColorSpace;R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=1.05;
const scene=new THREE.Scene();scene.background=new THREE.Color(0xd9b48a);scene.fog=new THREE.Fog(0xd9b48a,1500,4600);
const camera=new THREE.PerspectiveCamera(42,VW/VH,5,12000);
function resize(){VW=innerWidth;VH=innerHeight;R.setSize(VW,VH);camera.aspect=VW/VH;camera.updateProjectionMatrix();hud.width=VW*DPR;hud.height=VH*DPR;hud.style.width=VW+'px';hud.style.height=VH+'px'}resize();addEventListener('resize',resize);
scene.add(new THREE.HemisphereLight(0xfff0d8,0x5a4630,1.05));
const sun=new THREE.DirectionalLight(0xffe0b0,2.4);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
{const c=sun.shadow.camera;c.left=-900;c.right=900;c.top=900;c.bottom=-900;c.near=10;c.far=4000}sun.shadow.bias=-.0005;sun.shadow.normalBias=1.5;scene.add(sun);scene.add(sun.target);
const TL=new THREE.TextureLoader(),ANI=Math.min(8,R.capabilities.getMaxAnisotropy());
function tex(src,flip){const t=TL.load(src);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=ANI;if(flip){t.wrapT=THREE.RepeatWrapping;t.repeat.set(1,-1);t.offset.set(0,1)}return t}
const ground=new THREE.Mesh(new THREE.PlaneGeometry(WORLD,WORLD),new THREE.MeshStandardMaterial({map:tex('map.jpg'),roughness:1,metalness:0}));
ground.rotation.x=-Math.PI/2;ground.position.set(WORLD/2,0,WORLD/2);ground.receiveShadow=true;scene.add(ground);
const outer=new THREE.Mesh(new THREE.PlaneGeometry(24000,24000),new THREE.MeshStandardMaterial({color:0x8a7350,roughness:1}));outer.rotation.x=-Math.PI/2;outer.position.set(WORLD/2,-3,WORLD/2);scene.add(outer);
const M={tan:new THREE.MeshStandardMaterial({color:0xb39a6e,roughness:.7,metalness:.3}),dark:new THREE.MeshStandardMaterial({color:0x2a2724,roughness:.9}),
 steel:new THREE.MeshStandardMaterial({color:0x5f5c55,roughness:.45,metalness:.7}),conc:new THREE.MeshStandardMaterial({color:0x8e887c,roughness:.95}),
 skin:new THREE.MeshStandardMaterial({color:0xc9a27e,roughness:.8}),team:{b:new THREE.MeshStandardMaterial({color:0x2f6fe0,roughness:.55}),r:new THREE.MeshStandardMaterial({color:0xd0382a,roughness:.55})}};
const TOP={};function topMat(src){return TOP[src]||(TOP[src]=new THREE.MeshStandardMaterial({map:tex(src,true),alphaTest:.35,roughness:.75,metalness:.25}))}
const PLN={};function plnMat(src,extra){const k=src+(extra?'x':'');return PLN[k]||(PLN[k]=new THREE.MeshStandardMaterial(Object.assign({map:tex(src),alphaTest:.45,side:THREE.DoubleSide,roughness:.7,metalness:.2},extra||{})))}
function box(w,h,d,mat){const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat);m.castShadow=true;m.receiveShadow=true;return m}
function cyl(r,l,mat,n=12){const m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,l,n),mat);m.castShadow=true;return m}
function topBox(w,h,d,src,side){return box(w,h,d,[side,side,topMat(src),side,side,side])}
function plane(w,h,mat){const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),mat);m.rotation.x=-Math.PI/2;m.castShadow=true;return m}
function wheel(r,w){const m=cyl(r,w,M.dark,14);m.rotation.z=Math.PI/2;return m}
let TANKM=null;const TMAT={};
fetch('tank.json').then(r=>r.json()).then(d=>{const dec=(t,T)=>{const s=atob(t),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return new T(u.buffer)};
 const pos=new THREE.BufferAttribute(dec(d.P,Float32Array),3),nrm=new THREE.BufferAttribute(dec(d.N,Float32Array),3),uv=new THREE.BufferAttribute(dec(d.UV,Float32Array),2);
 const geo=ix=>{const g=new THREE.BufferGeometry();g.setAttribute('position',pos);g.setAttribute('normal',nrm);g.setAttribute('uv',uv);g.setIndex(new THREE.BufferAttribute(dec(ix,Uint32Array),1));g.computeBoundingSphere();return g};
 const tx=(f,c)=>{const t=TL.load(f);t.flipY=false;t.anisotropy=ANI;if(c)t.colorSpace=THREE.SRGBColorSpace;return t};const mr=tx('tank_mr.jpg');
 const mat=new THREE.MeshStandardMaterial({map:tx('tank_c.jpg',1),normalMap:tx('tank_n.jpg'),roughnessMap:mr,metalnessMap:mr,metalness:.6,roughness:1});
 const root=new THREE.Group(),hull=new THREE.Mesh(geo(d.H),mat),tur=new THREE.Group(),tm=new THREE.Mesh(geo(d.T),mat);tur.name='turret';
 tur.position.fromArray(d.pv);tm.position.set(-d.pv[0],-d.pv[1],-d.pv[2]);tur.add(tm);root.add(hull,tur);
 for(const m of[hull,tm]){m.castShadow=true;m.receiveShadow=true}TANKM=root;
 for(const[id,o]of MESH){if(o.m.userData.prim){scene.remove(o.m);scene.remove(o.ring);MESH.delete(id)}}}).catch(e=>console.warn('tank',e));
function tankModel(s){const c=TANKM.clone(true);let mat=TMAT[s];
 c.traverse(o=>{if(o.isMesh){if(!mat){mat=TMAT[s]=o.material.clone();mat.color.set(s==='b'?0xd6e2ff:0xffc4b8)}o.material=mat}});return c}
function mk(u){const s=u.s,G=new THREE.Group(),T=M.team[s];
 if(u.t==='tank'&&TANKM){const h=wsz('hull');const c=tankModel(s);c.scale.setScalar(h.h*1.08/0.8);G.add(c);
  const tur=c.getObjectByName('turret');const brl=new THREE.Group();G.userData={tur,brl,glb:true}}
 else if(u.t==='tank'){const h=wsz('hull');const hull=topBox(h.w*.84,15,h.h*.95,s+'_hull.png',M.tan);hull.position.y=17;G.add(hull);
  for(const k of[-1,1]){const tr=box(h.w*.2,17,h.h*.99,M.dark);tr.position.set(k*h.w*.41,9,0);G.add(tr)}
  const tur=new THREE.Group();tur.position.y=26;G.add(tur);const tb=box(h.w*.6,12,h.h*.4,M.tan);tb.position.set(0,0,8);tur.add(tb);
  const band=box(h.w*.62,12.6,5,T);band.position.set(0,0,-6);tur.add(band);const hat=cyl(6,4,M.tan);hat.position.set(-7,7,12);tur.add(hat);
  const brl=new THREE.Group();brl.position.set(0,1,-10);tur.add(brl);const b1=cyl(2.6,66,M.steel);b1.rotation.x=Math.PI/2;b1.position.z=-33;brl.add(b1);const mz=cyl(3.6,7,M.steel);mz.rotation.x=Math.PI/2;mz.position.z=-64;brl.add(mz);
  G.userData={tur,brl,prim:true}}
 else if(u.t==='jeep'){const j=wsz('jeep');const b=topBox(j.w*.86,15,j.h*.9,s+'_jeep.png',M.tan);b.position.y=16;G.add(b);
  for(const x of[-1,1])for(const z of[-1,1]){const w=wheel(8,7);w.position.set(x*j.w*.44,8,z*j.h*.3);G.add(w)}
  const gun=box(2,2,14,M.steel);gun.position.set(0,27,-6);G.add(gun);const st=box(j.w*.87,2,6,T);st.position.set(0,24,j.h*.05);G.add(st)}
 else if(u.t==='art'){const a=wsz('art');const ch=box(a.w*.8,16,a.h*.5,M.tan);ch.position.set(0,17,a.h*.18);G.add(ch);const cab=box(a.w*.8,10,a.h*.14,T);cab.position.set(0,30,a.h*.32);G.add(cab);
  for(const z of[-.02,.18,.38])for(const x of[-1,1]){const w=wheel(9,8);w.position.set(x*a.w*.42,9,z*a.h);G.add(w)}
  const gun=new THREE.Group();gun.position.set(0,30,a.h*.12);G.add(gun);const bb=cyl(3.4,a.h*.62,M.steel);bb.rotation.x=Math.PI/2;bb.position.z=-a.h*.31;gun.add(bb);gun.rotation.x=.12;G.userData={brl:gun}}
 else if(u.t==='heli'){const b=wsz('heli'),r=wsz('rotor');const air=new THREE.Group();G.add(air);
  const body=plane(b.w,b.h,plnMat(s+'_heli.png'));air.add(body);const rot=plane(r.w*1.35,r.h*1.35,plnMat(s+'_rotor.png',{transparent:true,opacity:.75,alphaTest:.2}));rot.position.set(0,6,-b.h*.085);air.add(rot);G.userData={air,rot}}
 else{const g2=new THREE.Group();G.add(g2);const body=cyl(3.4,10,M.tan,8);body.position.y=9;g2.add(body);const leg=box(6,7,3,M.dark);leg.position.y=3.5;g2.add(leg);
  const head=new THREE.Mesh(new THREE.SphereGeometry(3.3,10,8),T);head.position.y=16.5;head.castShadow=true;g2.add(head);
  if(u.t==='inf'){const rf=box(1.2,1.2,11,M.dark);rf.position.set(2.5,11,-5);g2.add(rf)}else{const tb=cyl(1.8,16,M.dark,8);tb.rotation.x=Math.PI/2;tb.position.set(3,15,-2);g2.add(tb)}
  g2.scale.setScalar(1.5);G.userData={g2}}
 return G}
// buildings
const BH={hq:44,bar:16,fac:36,pad:2.5,oil:12},BMESH={b:{},r:{}};
for(const s of'br')for(const k in BASE[s]){const b=BASE[s][k],z=wsz(k);const m=topBox(z.w,BH[k],z.h,s+'_'+k+'.png',M.conc);m.position.set(b.x,BH[k]/2,b.y);m.rotation.y=-b.rot;scene.add(m);BMESH[s][k]=m}
// rings, pools
const ringGeo=new THREE.RingGeometry(.86,1,40);ringGeo.rotateX(-Math.PI/2);
function radTex(stops){const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d'),gr=x.createRadialGradient(32,32,0,32,32,32);stops.forEach(([o,col])=>gr.addColorStop(o,col));x.fillStyle=gr;x.fillRect(0,0,64,64);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t}
const SOFT=radTex([[0,'rgba(255,255,255,1)'],[.5,'rgba(255,255,255,.55)'],[1,'rgba(255,255,255,0)']]),HOT=radTex([[0,'rgba(255,255,255,1)'],[.25,'rgba(255,230,160,.95)'],[.6,'rgba(255,140,40,.5)'],[1,'rgba(255,80,0,0)']]);
function pool(n,map,blend){const a=[];for(let i=0;i<n;i++){const s=new THREE.Sprite(new THREE.SpriteMaterial({map,transparent:true,depthWrite:false,blending:blend,fog:true}));s.visible=false;scene.add(s);a.push(s)}return a}
const PS=pool(420,SOFT,THREE.NormalBlending),PA=pool(320,HOT,THREE.AdditiveBlending);
const TR=[];for(let i=0;i<160;i++){const m=new THREE.Mesh(new THREE.BoxGeometry(1,1,1),new THREE.MeshBasicMaterial({color:0xffe9a0,fog:false}));m.visible=false;scene.add(m);TR.push(m)}
const MESH=new Map(),DMESH=new Map();
// camera
const cam={tx:1024,tz:1024,dist:950,yaw:0,shake:0};
function pitch(){return .78+Math.min(1,Math.max(0,(cam.dist-450)/2200))*.42}
function placeCam(){const p=pitch(),h=Math.sin(p)*cam.dist,r=Math.cos(p)*cam.dist,sk=cam.shake;
 camera.position.set(cam.tx+Math.sin(cam.yaw)*r+(Math.random()-.5)*sk,h+(Math.random()-.5)*sk,cam.tz+Math.cos(cam.yaw)*r+(Math.random()-.5)*sk);camera.lookAt(cam.tx,0,cam.tz);camera.updateMatrixWorld()}
function clampCam(){cam.dist=Math.max(330,Math.min(intro?5000:2600,cam.dist));cam.tx=Math.max(0,Math.min(WORLD,cam.tx));cam.tz=Math.max(0,Math.min(WORLD,cam.tz))}
function look(x,y){cam.tx=x;cam.tz=y;clampCam()}
const RC=new THREE.Raycaster(),GP=new THREE.Plane(new THREE.Vector3(0,1,0),0),V2=new THREE.Vector2(),V3=new THREE.Vector3();
function groundAt(sx,sy){placeCamNoShake();V2.set(sx/VW*2-1,-(sy/VH)*2+1);RC.setFromCamera(V2,camera);const hit=RC.ray.intersectPlane(GP,V3);return hit?{x:hit.x,y:hit.z}:null}
function placeCamNoShake(){const s=cam.shake;cam.shake=0;placeCam();cam.shake=s}
function scr(x,h,y){V3.set(x,h,y).project(camera);return{x:(V3.x+1)/2*VW,y:(1-V3.y)/2*VH,ok:V3.z<1&&V3.z>-1}}
function onScreen(p){const q=scr(p.x,0,p.y);return q.ok&&q.x>-80&&q.x<VW+80&&q.y>-80&&q.y<VH+80}
// ---------- input ----------
const pts=new Map();let drag=null,pinch=null;
function keepUnder(w0,sx,sy){for(let i=0;i<3;i++){const w=groundAt(sx,sy);if(!w)return;cam.tx+=w0.x-w.x;cam.tz+=w0.y-w.y;clampCam()}}
cv.addEventListener('pointerdown',ev=>{cv.setPointerCapture(ev.pointerId);pts.set(ev.pointerId,{x:ev.clientX,y:ev.clientY});
 if(pts.size===1)drag={x:ev.clientX,y:ev.clientY,w0:groundAt(ev.clientX,ev.clientY),moved:false};
 if(pts.size===2){const[a,b]=[...pts.values()];pinch={d:Math.hypot(a.x-b.x,a.y-b.y),dist:cam.dist,yaw:cam.yaw,ang:Math.atan2(b.y-a.y,b.x-a.x),w0:groundAt((a.x+b.x)/2,(a.y+b.y)/2)};drag=null}});
cv.addEventListener('pointermove',ev=>{if(!pts.has(ev.pointerId)||intro)return;pts.set(ev.pointerId,{x:ev.clientX,y:ev.clientY});
 if(pinch&&pts.size===2){const[a,b]=[...pts.values()];cam.dist=pinch.dist*pinch.d/Math.max(20,Math.hypot(a.x-b.x,a.y-b.y));cam.yaw=pinch.yaw-(Math.atan2(b.y-a.y,b.x-a.x)-pinch.ang);clampCam();if(pinch.w0)keepUnder(pinch.w0,(a.x+b.x)/2,(a.y+b.y)/2);return}
 if(drag&&drag.w0){if(Math.hypot(ev.clientX-drag.x,ev.clientY-drag.y)>10)drag.moved=true;if(drag.moved)keepUnder(drag.w0,ev.clientX,ev.clientY)}});
function up(ev){pts.delete(ev.pointerId);if(pts.size<2)pinch=null;if(drag&&!drag.moved&&pts.size===0)tap(ev.clientX,ev.clientY);if(pts.size===0)drag=null}
cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',ev=>{pts.delete(ev.pointerId);drag=null;pinch=null});
cv.addEventListener('wheel',ev=>{if(intro)return;const w0=groundAt(ev.clientX,ev.clientY);cam.dist*=ev.deltaY<0?.9:1.1;clampCam();if(w0)keepUnder(w0,ev.clientX,ev.clientY)},{passive:true});
function hitUnit(sx,sy,s){let best=null,bd=1e9;for(const u of U){if(u.hp<=0||u.s!==s)continue;const st=ST[u.t],h=st.air?LIFT:10,a=scr(u.x,h,u.y),b=scr(u.x+st.sz*.5,h,u.y);if(!a.ok)continue;
 const r=Math.max(26,Math.hypot(b.x-a.x,b.y-a.y)*1.1),d=Math.hypot(a.x-sx,a.y-sy);if(d<r&&d<bd){bd=d;best=u}}return best}
function tap(x,y){if(!started||over)return;const mine=hitUnit(x,y,'b');if(mine){sel.has(mine)?sel.delete(mine):sel.add(mine);return}
 const w=groundAt(x,y);if(!w)return;const foe=hitUnit(x,y,'r')||(hq.r>0&&dist(w,BASE.r.hq)<140?HQE.r:null);
 if(foe&&sel.size){orderAttack([...sel],foe);pings.push({x:foe.x,y:foe.y,t:0,c:'#ff4a3a'});return}
 if(sel.size){orderMove([...sel],w.x,w.y,false);pings.push({x:w.x,y:w.y,t:0,c:'#7dff8a'})}}
// ---------- render ----------
const tmpV=new THREE.Vector3();
function render(now){placeCam();scene.fog.near=cam.dist*1.15;scene.fog.far=cam.dist*3.6+800;sun.position.set(cam.tx-700,1100,cam.tz-450);sun.target.position.set(cam.tx,0,cam.tz);sun.target.updateMatrixWorld();
 const alive=new Set();
 for(const u of U){if(u.hp<=0)continue;alive.add(u.id);let o=MESH.get(u.id);const st=ST[u.t];
  if(!o){const m=mk(u);const ring=new THREE.Mesh(ringGeo,new THREE.MeshBasicMaterial({color:u.s==='b'?0x3d8bff:0xff4a3a,transparent:true,opacity:.45,depthWrite:false}));ring.scale.setScalar(st.sz*.5);scene.add(m);scene.add(ring);o={m,ring};MESH.set(u.id,o)}
  const m=o.m,ud=m.userData;m.position.set(u.x,0,u.y);m.rotation.y=-u.rot;
  o.ring.position.set(u.x,1.2,u.y);o.ring.material.color.set(sel.has(u)?0x7dff8a:(u.s==='b'?0x3d8bff:0xff4a3a));o.ring.material.opacity=sel.has(u)?.95:.4;
  const rc=(u.recoil||0);
  if(u.t==='tank'){ud.tur.rotation.y=-(u.tur-u.rot);if(ud.glb)ud.tur.position.z=0.15+rc*0.03;else ud.brl.position.z=-10+rc*7}
  else if(u.t==='art'){ud.brl.position.z=ST.art.sz*.12+rc*8}
  else if(u.t==='heli'){ud.air.position.y=LIFT+Math.sin(u.bob*2.6)*4;ud.rot.rotation.z=now/26;ud.air.rotation.z=Math.sin(u.bob*1.3)*.05;o.ring.position.y=1.2}
  else if(ud.g2){ud.g2.position.y=u.moving?Math.abs(Math.sin(u.bob*12))*1.6:0;ud.g2.rotation.z=u.moving?Math.sin(u.bob*12)*.08:0}}
 for(const[id,o]of MESH)if(!alive.has(id)){scene.remove(o.m);scene.remove(o.ring);MESH.delete(id)}
 // HQ destroyed
 for(const s of'br')if(hq[s]<=0&&BMESH[s].hq.visible){BMESH[s].hq.visible=false;DEC.push({k:'crater',x:BASE[s].hq.x,y:BASE[s].hq.y,rot:0,t:0,s:2.4,fire:12})}
 // decals / wrecks
 for(const d of DEC){let m=DMESH.get(d);
  if(!m){if(d.k==='crater'){const z=wsz('crater'),k=d.s||1;m=plane(z.w*k,z.h*k,new THREE.MeshStandardMaterial({map:tex('b_crater.png'),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,roughness:1}));m.castShadow=false;m.receiveShadow=true;m.position.set(d.x,.6,d.y);m.rotation.z=d.rot}
   else{const z=wsz(d.k);m=topBox(z.w*.9,12,z.h*.92,'b_'+d.k+'.png',M.dark);m.position.set(d.x,6,d.y);m.rotation.y=-d.rot}
   scene.add(m);DMESH.set(d,m)}
  if(d.k==='crater')m.material.opacity=Math.max(0,.9-d.t/70);
  if(d.fire&&d.t<d.fire&&Math.random()<.5){const big=d.s>2;FX.push({k:'fire',x:d.x+(Math.random()-.5)*(big?140:24),y:d.y+(Math.random()-.5)*(big?140:24),z:8,vx:0,vy:0,t:0,T:.5+Math.random()*.4,r:big?16:8});
   if(Math.random()<.4)FX.push({k:'smoke',x:d.x,y:d.y,z:20,vx:6,vy:0,t:0,T:2.4,r:big?26:12,c:'#2b2824',a0:.5,rise:38})}}
 for(const[d,m]of DMESH)if(!DEC.includes(d)){scene.remove(m);DMESH.delete(d)}
 for(const s of'br'){const B=BASE[s];if(hq[s]>0&&hq[s]<HQMAX*.5&&Math.random()<.3)FX.push({k:'smoke',x:B.hq.x+(Math.random()-.5)*120,y:B.hq.y+(Math.random()-.5)*120,z:50,vx:8,vy:0,t:0,T:2.4,r:24,c:'#2b2824',a0:.45,rise:40})}
 // fx sprites
 let ia=0,is=0;
 for(const f of FX){const k=f.t/f.T;
  if(f.k==='smoke'||f.k==='debris'){if(is>=PS.length)continue;const sp=PS[is++];sp.visible=true;
   if(f.k==='smoke'){sp.position.set(f.x,(f.z||0)+4,f.y);const r=f.r*(1+k*1.8)*2;sp.scale.set(r,r,1);sp.material.color.set(f.c);sp.material.opacity=(f.a0||.55)*(1-k)}
   else{sp.position.set(f.x,Math.sin(Math.PI*k)*55+2,f.y);sp.scale.set(5,5,1);sp.material.color.set('#1d1a16');sp.material.opacity=1-k}}
  else if(f.k==='fire'||f.k==='flash'||f.k==='blast'){if(ia>=PA.length)continue;const sp=PA[ia++];sp.visible=true;
   if(f.k==='fire'){sp.position.set(f.x,(f.z||6)+k*24,f.y);const r=f.r*(1-k*.4)*2.4;sp.scale.set(r,r,1);sp.material.color.set(k<.3?'#fff0c0':k<.6?'#ffa040':'#c04018');sp.material.opacity=1-k}
   else if(f.k==='flash'){sp.position.set(f.x,(f.l||6)+4,f.y);const r=f.r*2.4;sp.scale.set(r,r,1);sp.material.color.set('#ffffff');sp.material.opacity=1-k}
   else{sp.position.set(f.x,18,f.y);const r=f.r*(.6+k)*2.6;sp.scale.set(r,r,1);sp.material.color.set('#ffffff');sp.material.opacity=(1-k)*.95}}}
 for(let i=is;i<PS.length;i++)PS[i].visible=false;for(let i=ia;i<PA.length;i++)PA[i].visible=false;
 // projectiles
 let ip=0;for(const p of P){if(ip>=TR.length)break;const m=TR[ip++],k=p.t/p.T;m.visible=true;
  if(p.kind==='a'){const x=p.sx+(p.tx-p.sx)*k,y=p.sy+(p.ty-p.sy)*k,h=Math.sin(Math.PI*k)*320+10;m.position.set(x,h,y);m.scale.set(7,7,7);m.rotation.set(0,0,0);m.material.color.set(0x3a3630)}
  else{const L0=p.l0*(1-k)+p.l1*k+8,k0=Math.max(0,k-.12),x0=p.sx+(p.tx-p.sx)*k0,y0=p.sy+(p.ty-p.sy)*k0,x=p.sx+(p.tx-p.sx)*k,y=p.sy+(p.ty-p.sy)*k;
   m.position.set((x+x0)/2,L0,(y+y0)/2);const len=Math.max(6,Math.hypot(x-x0,y-y0));tmpV.set(x,L0,y);m.lookAt(tmpV);const w={b:1.6,m:2.2,s:3.2,r:3}[p.kind];m.scale.set(w,w,len);
   m.material.color.set({b:0xffe9a0,m:0xffd27a,s:0xfff1c2,r:0xffffff}[p.kind])}}
 for(let i=ip;i<TR.length;i++)TR[i].visible=false;
 R.render(scene,camera);
 // HUD overlay: hp bars + pings
 hg.setTransform(DPR,0,0,DPR,0,0);hg.clearRect(0,0,VW,VH);
 for(const u of U){const st=ST[u.t];if(u.hp>=st.hp&&!sel.has(u))continue;const h=(st.air?LIFT:0)+st.sz*.45,a=scr(u.x,h,u.y);if(!a.ok)continue;const w=Math.max(22,Math.min(60,st.sz*.55));
  hg.fillStyle='#000b';hg.fillRect(a.x-w/2-1,a.y-12,w+2,6);hg.fillStyle=u.hp>st.hp*.5?(u.s==='b'?'#4aa3ff':'#ff4a3a'):'#ffb02e';hg.fillRect(a.x-w/2,a.y-11,w*u.hp/st.hp,4)}
 for(const p of pings){const k=p.t/.6,a=scr(p.x,0,p.y);if(!a.ok)continue;hg.strokeStyle=p.c;hg.globalAlpha=1-k;hg.lineWidth=3;hg.beginPath();hg.ellipse(a.x,a.y,10+30*k,6+18*k,0,0,7);hg.stroke();hg.globalAlpha=1}
 // minimap
 mg.setTransform(1,0,0,1,0,0);mg.clearRect(0,0,236,236);mg.drawImage(MAPI,0,0,236,236);const s=236/WORLD;
 for(const sd of'br')if(hq[sd]>0){mg.fillStyle=sd==='b'?'#2a7bff':'#ff3a2a';mg.fillRect(BASE[sd].hq.x*s-10,BASE[sd].hq.y*s-10,20,20)}
 for(const u of U)if(u.hp>0){mg.fillStyle=u.s==='b'?'#9fd6ff':'#ff9a8a';mg.fillRect(u.x*s-3,u.y*s-3,6,6)}
 const c=[groundAt(0,VH*.12),groundAt(VW,VH*.12),groundAt(VW,VH),groundAt(0,VH)];if(c.every(Boolean)){mg.strokeStyle='#ffd35a';mg.lineWidth=2;mg.beginPath();c.forEach((q,i)=>i?mg.lineTo(q.x*s,q.y*s):mg.moveTo(q.x*s,q.y*s));mg.closePath();mg.stroke()}}
const MAPI=new Image();MAPI.src='map.jpg';
