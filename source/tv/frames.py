# إطارات الشخصيات: f3 مربع والراس طالع (للكبير)، f2 مربع (للصغير). من ch/<اسم>.webp. وكمان اللوغو بدقة عالية
import http.server,functools,threading,io,numpy as np
from playwright.sync_api import sync_playwright
from PIL import Image
D='/home/claude/tops-levels/docs/'
N={"tops":"#7fd0ff,#2f8ff0,#1c5fae","jiddo":"#b3c0ff,#5b6fe6,#36439f","teta":"#d3b8ff,#8a5be0,#5a2f94","mom":"#92ebe3,#1fb3a8,#0f7a72","dad":"#ff9f99,#ee2f45,#a3142b","sami":"#ffc98a,#ff8a1f,#b85a00","lulu":"#ffe98a,#ffb71c,#b97a00","ziad":"#a9e9a6,#27ad50,#157038","uncle":"#dcf293,#93c524,#5e8411","neighbor":"#ffb9d3,#f0528c,#a3265a","abu":"#efcda4,#c2823f,#7d4d1e","delivery":"#a5effd,#1fb6dc,#0c7997"}
CSS='''*{box-sizing:border-box}body{margin:0;background:none}.k{position:relative;width:188px;height:188px}.q{position:absolute;left:16px;top:27px;width:156px;height:156px;border-radius:32px;border:2px solid var(--d);background:linear-gradient(var(--a),var(--b));box-shadow:0 5px 0 var(--d)}
.q:before{content:"";position:absolute;left:5px;right:5px;top:5px;bottom:5px;border:1.5px solid rgba(255,255,255,.75);border-radius:25px}.q div{position:absolute}.q img{position:absolute;left:50%;transform:translateX(-50%)}
.p .q div{top:-29px;bottom:0;left:-18px;right:-18px;clip-path:polygon(0 0,100% 0,100% 120px,calc(100% - 18px) 120px,calc(100% - 18px) calc(100% - 30px),calc(100% - 20px) calc(100% - 19px),calc(100% - 27px) calc(100% - 9px),calc(100% - 37px) calc(100% - 2px),calc(100% - 48px) 100%,48px 100%,37px calc(100% - 2px),27px calc(100% - 9px),20px calc(100% - 19px),18px calc(100% - 30px),18px 120px,0 120px)}.p img{top:3px;height:196px}
.b.k{width:160px;height:163px}.b .q{left:2px;top:1px}.b .q div{left:0;right:0;top:0;bottom:0;overflow:hidden;border-radius:30px}.b img{top:12px;height:176px}'''
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',8170),functools.partial(H,directory=D));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':400,'height':300},device_scale_factor=2);g.goto('http://127.0.0.1:8170/tv/ver.txt')
    for n,c in N.items():
        a,z,d=c.split(',')
        for cl,o in(('k p','f3'),('k b','f2')):
            g.set_content(f'<style>{CSS}</style><div class="{cl}"><div class="q" style="--a:{a};--b:{z};--d:{d}"><div><img src="http://127.0.0.1:8170/tv/ch/{n}.webp"></div></div></div>');g.wait_for_function("document.images[0].complete&&document.images[0].naturalWidth");im=Image.open(io.BytesIO(g.locator('.k').screenshot(omit_background=True)))
            if o=='f2':im=im.resize((160,163),Image.LANCZOS)
            im.save(D+f'tv/ch/{o}/{n}.webp',quality=90,method=6)
