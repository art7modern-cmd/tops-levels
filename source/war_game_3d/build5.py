import re,json
t=open('tpl4.html').read()
head,script=t.split('<script>',1); script,tail=script.split('</script>',1)
def seg(a,b): i=script.index(a); j=script.index(b,i); return script[i:j]
A=seg('const INFO','const IMG={}')+[l for l in script.split('\n') if l.startswith('const wsz')][0]+'\n'
B=seg('// bases (red mirrors blue)','// ---------- input ----------')
B='\n'.join(l for l in B.split('\n') if not l.startswith('function onScreen'))
C=seg("document.getElementById('bAll')","let intro=null;")
D=script[script.index('let last=performance.now()'):]
I='''document.getElementById('m1').onclick=()=>{try{AC=new(window.AudioContext||window.webkitAudioContext)()}catch(e){}document.getElementById('ov').style.display='none';intro={t:0};const tt=document.getElementById('title');setTimeout(()=>tt.classList.add('on'),300);setTimeout(()=>tt.classList.remove('on'),2900)};
function stepIntro(dt){intro.t+=dt;const k=Math.min(1,intro.t/3.6),e=k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;
 const bx=BASE.b.hq.x+380,by=BASE.b.hq.y-260;cam.dist=4200+(950-4200)*e;cam.yaw=.9*(1-e);cam.tx=1024+(bx-1024)*e;cam.tz=1024+(by-1024)*e;
 if(k>=1){intro=null;started=true;say('⚔️ المعركة بلّشت!')}}
cam.dist=4200;cam.yaw=.9;
'''
js="import * as THREE from 'three';\n"+A+"let intro=null;\n"+B+open('three_part.js').read()+C+I+D
head=head.replace('<canvas id="cv"></canvas>','<canvas id="cv"></canvas><canvas id="hud2" style="position:fixed;inset:0;pointer-events:none"></canvas>')
head=head.replace('<title>حرب توبس – الكاميرا المايلة</title>','<title>حرب توبس 3D</title>\n<meta name="claude:search" content="A 3D real-time strategy war game prototype: blue army against red army on a river battlefield with tanks, helicopters, artillery and bases. Drag to pan, pinch to zoom and rotate, tap units to command them.">')
out=head+'<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>\n<script type="module">\n'+js+'</script>'+tail
for bad in ['camK','unproj','proj(','cam.bw','cam.x','cam.y',' g.','(g.']:
    if bad in js: print('WARN',bad,[m.start() for m in re.finditer(re.escape(bad),js)][:3])
open('tpl5.html','w').write(out)
info=json.load(open('site/info.json')); final=out.replace('__INFO__',json.dumps(info,separators=(',',':')))
open('site/index.html','w').write(final)
open('/tmp/g5.mjs','w').write(re.search(r'<script type="module">\n(.*)</script>',final,re.S).group(1))
print('ok')
