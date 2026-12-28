# نسخة تجربة تنلعب لحالها (صور مدموجة) → /home/claude/w/arctry/index.html
import base64,os,glob,re
R='/home/claude/tops-levels/';A='/home/claude/w/v7/base/assets/';H=os.path.dirname(os.path.abspath(__file__))+'/'
d=lambda f,m:'data:'+m+';base64,'+base64.b64encode(open(f,'rb').read()).decode()
img='{'+','.join('"%s":"%s"'%(os.path.basename(f)[:-5],d(f,'image/webp')) for f in glob.glob(R+'modules/arcade/*.webp'))+'}'
css=open(A+'extra.css').read();css='\n'.join(l for l in css.split('\n') if re.match(r'\s*(\.ag|\.bme|\.bx2|@keyframes (ag|av|spl)|\.splat)',l) or '.bmeav' in l)
h='''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no"><title>ألعاب سريعة: تجربة</title><style>
@font-face{font-family:B;src:url(%s)}:root{--navy:#162048;--yel:#ffd23c}*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}html,body{margin:0;height:100%%;overflow:hidden;background:#5cb8f2;color:var(--navy);font-family:B,sans-serif}
%s
#wrap{max-width:480px;height:100dvh;margin:auto;position:relative;overflow:hidden}#ag{position:absolute;inset:0;display:none;flex-direction:column;align-items:center;padding:14px 0 0}#ag.on{display:flex}.agA{min-height:0!important}
.hd{width:94%%;display:flex;align-items:center;gap:10px;color:#fff;font-size:24px;text-shadow:0 2px 0 var(--navy)}.hd b{flex:1;text-align:center}.hd button,.hd span{border:3px solid var(--navy);border-radius:16px;background:#fff;color:var(--navy);font:inherit;font-size:20px;text-shadow:none;min-width:58px;height:46px;display:flex;align-items:center;justify-content:center;cursor:pointer}
.tb{width:94%%;height:12px;border:2.5px solid var(--navy);border-radius:9px;background:#ffffff88;margin-top:10px;overflow:hidden}.tb i{display:block;height:100%%;background:#3fb950;margin-inline-start:0}
#mn{height:100%%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;padding:20px;text-align:center}#mn h1{margin:0;color:#fff;font-size:32px;text-shadow:0 3px 0 var(--navy)}#mn p{margin:0;min-height:30px;font-size:21px;color:#fff;text-shadow:0 2px 0 var(--navy)}
#mn button{width:min(340px,92%%);height:150px;border:3px solid var(--navy);border-radius:28px;box-shadow:0 6px 0 var(--navy);font:inherit;font-size:27px;color:#fff;text-shadow:0 2px 0 var(--navy),0 0 6px var(--navy);background-size:cover;background-position:center 85%%;cursor:pointer}#mn button:active{transform:translateY(4px);box-shadow:0 2px 0 var(--navy)}
</style></head><body><div id="wrap"><div id="mn"><h1>جرّب اللعبتين</h1><p id="rs"></p><button id="g1b">🎈 فقّع البالونات</button><button id="g2b">🚀 صيد الجواب</button></div>
<div id="ag" class="agscr"><div class="hd"><button id="bk">✕</button><b id="agT"></b><span id="agS">0</span></div><div class="tb"><i id="agTB"></i></div><div class="agA" id="agA"></div></div></div>
<script>
const ARC_IMG=%s;window.ARC_IMG=ARC_IMG;window.ARC_BASE="x";
const $=i=>document.getElementById(i),LANG="ar",AR=x=>String(x),tL=x=>x,opts={sound:true},players=[{av:"sami"}],cur=0,pav=()=>'<img src="%s" style="width:96px;border-radius:20px;border:3px solid #162048;background:#cfeaff;display:block">';
let AC,AG=null;const GPLAY={balloon(){},math(){}},xrnd=n=>Math.floor(Math.random()*n),xshuf=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=xrnd(i+1);[a[i],a[j]]=[a[j],a[i]]}return a};
function agAdd(n){if(!AG||AG.stop)return;AG.sc=Math.max(0,Math.round(AG.sc+n));$("agS").textContent=AG.sc}
function agFx(x,y,t,c){const f=document.createElement("div");f.className="agfx "+(c||"");f.textContent=t;f.style.left=x+"px";f.style.top=y+"px";$("agA").appendChild(f);setTimeout(()=>f.remove(),800)}
function agClear(){AG.stop=true;cancelAnimationFrame(AG.raf);cancelAnimationFrame(AG.raf2);AG.timers.forEach(clearInterval)}
function tick(){if(!AG||AG.stop)return;const l=Math.max(0,AG.end-Date.now());AG.left=l/1000;$("agTB").style.width=Math.min(100,l/AG.t/10)+"%%";if(!l){const s=AG.sc;agClear();AG=null;menu("نتيجتك: "+s+" 🏆");return}AG.raf=requestAnimationFrame(tick)}
function menu(t){$("ag").classList.remove("on");$("mn").style.display="";$("rs").textContent=t||""}
window.agStart=function(k){const t={balloon:40,math:45}[k];AG={k,sc:0,t,left:t,timers:[]};$("mn").style.display="none";$("ag").classList.add("on");$("agT").textContent={balloon:"فقّع البالونات",math:"صيد الجواب"}[k];$("agS").textContent=0;$("agTB").style.width="100%%";const a=$("agA"),me=AG;a.className="agA ag-"+k;let n=3;const c=()=>{if(AG!==me)return;if(n){a.innerHTML='<div class="agcd">'+n--+'</div>';setTimeout(c,650)}else{a.innerHTML="";AG.end=Date.now()+t*1000;tick();GPLAY[k](a)}};c()};
$("bk").onclick=()=>{if(AG){agClear();AG=null}menu()};$("g1b").onclick=()=>agStart("balloon");$("g2b").onclick=()=>agStart("math");$("g1b").style.backgroundImage="url("+ARC_IMG.park+")";$("g2b").style.backgroundImage="url("+ARC_IMG.space+")";
</script><script>%s
%s</script></body></html>'''%(d(A+'BalooBhaijaan2-ExtraBold.ttf','font/ttf'),css,img,d(A+'av_sami.webp','image/webp'),open(H+'balloon.js').read(),open(H+'math.js').read())
os.makedirs('/home/claude/w/arctry',exist_ok=True);open('/home/claude/w/arctry/index.html','w').write(h);print(len(h)//1024,'KB')
