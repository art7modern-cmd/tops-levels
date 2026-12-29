# بيصوّر افتتاحية العيلة لقطة لقطة ويركّب الموسيقى -> mp4
import http.server,functools,threading,subprocess,sys,os
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',8141),functools.partial(H,directory='/home/claude/tops-levels/docs'));threading.Thread(target=s.serve_forever,daemon=True).start()
OUT=sys.argv[1];FPS=int(sys.argv[2]);W=int(sys.argv[3]);A=float(sys.argv[4]);Z=float(sys.argv[5])
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':W,'height':W*9//16});g=c.new_page();g.goto('http://127.0.0.1:8141/tv/index.html');g.wait_for_timeout(1200)
    g.evaluate("""()=>{var n=setTimeout(()=>{},0);while(n--)clearTimeout(n);var S=document.getElementById('sg');S.classList.add('sw');
S.innerHTML='<div class="fl"><i></i></div><div class="ab" id="lr"><i></i></div><div class="ab" id="fw"></div><div class="ab" id="lg"><div class="lw"><img src="ch/logo_ar.webp"><s style="animation-duration:.8s;animation-delay:1.3s;-webkit-mask-image:url(ch/logo_ar.webp)"></s></div><u></u></div>';
document.getElementById('lr').style.transition='none';document.getElementById('lr').animate([{opacity:0,transform:'scale(.3)'},{opacity:1,transform:'none'}],{delay:735,duration:600,easing:'cubic-bezier(.2,1.2,.4,1)',fill:'both'});
family(S);for(let i=0;i<70;i++){let a=Math.random()*6.283,r=150+Math.random()*330,X=Math.cos(a)*r,Y=Math.sin(a)*r*.72-70,q=Math.random()*700-350,d=document.createElement('div');d.className='bf';d.style.cssText='left:640px;top:330px;opacity:0;background:'+["#ffc928","#ee2f45","#2f8ff0","#27ad50","#b06bff","#fff","#ff8a3d"][i%7];S.appendChild(d);d.animate([{transform:'scale(.3)',opacity:1,easing:'cubic-bezier(.1,.75,.3,1)'},{transform:`translate(${X}px,${Y}px) rotate(${q}deg)`,opacity:1,offset:.38,easing:'cubic-bezier(.4,0,.8,.6)'},{transform:`translate(${X*1.18}px,${Y+400}px) rotate(${q*2.4}deg) scale(.75)`,opacity:0}],{delay:735,duration:2200,fill:'forwards'})}
window.AN=document.getAnimations();AN.forEach(a=>a.pause())}""");g.wait_for_timeout(500)
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',str(FPS),'-i','-']+(['-itsoffset',str(-A)] if A else [])+['-i','/home/claude/tops-levels/docs/tv/sfx/intro.mp3','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-t',str(Z-A),OUT],stdin=subprocess.PIPE)
    for i in range(int((Z-A)*FPS)):
        g.evaluate("t=>AN.forEach(a=>{a.currentTime=t})",(A+i/FPS)*1000);ff.stdin.write(g.screenshot(type='jpeg',quality=95))
    ff.stdin.close();ff.wait()
