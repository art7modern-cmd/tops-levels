# لاعبين على السيرفر الحقيقي (run.sh): المضيف بإطار التطبيق، اتنين من شبكة البيت، والرابع بالطريقة القديمة سوا معهم
import os
def join(b,E,W,av):
    ip,pa,pb=os.environ['LAN'].split();ip='127.0.0.2';B=f'http://127.0.0.1:{pb}'
    c=b.new_context(viewport={'width':1280,'height':720});c.add_init_script("""window.__o=console.log;window.TV_BK=['ws://127.0.0.1:8899'];(function(){var q=[],w=new WebSocket('ws://'+location.host+'/ws?c=bridgebridge1');function s(m){w.readyState==1?w.send(m):q.push(m)}w.onopen=function(){q.forEach(function(m){w.send(m)})};
w.onmessage=function(e){if(e.data[1]=='M')lanMsg(e.data.slice(3,-1),+e.data[2])};
window.TopsTV={lan(){return window.__no?'':'http://%s:%s/'},lanOpen(c){s('{O'+c+'}')},lanSend(m){s('{S'+m+'}')},toPhone(){},canSay(){return true},hush(){},say(t,l,n){(window.__say=window.__say||[]).push(t);setTimeout(()=>sayDone(n),900)}}})();
var _o;Object.defineProperty(window,'qrcode',{configurable:true,set(o){if(_o){Object.assign(_o,o);return}_o=function(a,b){var q=o(a,b),d=q.addData;q.addData=function(u){window.__qr=u;d.call(q,u)};return q};Object.assign(_o,o)},get(){return _o}});"""%(ip,pa))
    tv=c.new_page();tv.on('pageerror',lambda e:E.append('TV '+str(e)[:250]));tv.goto(B+'/tv/?app=1');tv.wait_for_timeout(2000);code=tv.evaluate("TVT.code()");tv.screenshot(path=W+'1.png');U=tv.evaluate('__qr');print('QR',U)
    class Host:
        def __init__(s,g):s.g=g;s.f=g.frames[1]
        def __getattr__(s,n):return getattr(s.g if n in('mouse','screenshot') else s.f,n)
    def np(u,bk=0):
        c=b.new_context(viewport={'width':390,'height':780},has_touch=True)
        c.add_init_script("if(location.hostname=='127.0.0.2')delete Navigator.prototype.wakeLock")
        if bk:c.add_init_script("window.TV_BK=['ws://127.0.0.1:8899']")
        g=c.new_page();g.on('pageerror',lambda e:E.append('PH '+str(e)[:250]));g.on('response',lambda r:r.status>=400 and E.append(f'{r.status} {r.url}'));g.goto(u);return g
    h=np(B+'/host.html#'+code);h.wait_for_timeout(700);ph=[Host(h),np(U),np(U)]
    for g,a in zip(ph,av):g.wait_for_selector('[data-a]');g.click(f'[data-a={a}]')
    ph[0].wait_for_timeout(500);ph[0].click('[data-q]');tv.wait_for_timeout(1500);tv.screenshot(path=W+'old.png');O=tv.evaluate('__qr');print('OLD',O,[g.evaluate('document.querySelector("video")?!document.querySelector("video").paused:navigator.wakeLock?"wl":0') for g in ph])
    g=np('http://127.0.0.1:8140/tv/#'+O.split('#')[1],1);ph.append(g);g.wait_for_selector('[data-a]');g.click('[data-a=lulu]');ph[0].click('[data-q]')
    bad=np(f'http://{ip}:{pa}/tv/#aaaaaaaaaaaaa');print('رمز غلط',bad.evaluate("new Promise(r=>{var w=new WebSocket('ws://'+location.host+'/ws?c=aaaaaaaaaaaaa');w.onopen=()=>r('دخل!');w.onerror=()=>r('مرفوض')})"));bad.close();E[:]=[x for x in E if not x.startswith('403')]
    return tv,ph
