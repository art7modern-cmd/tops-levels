from lt import *
t.serve('/home/claude/w/bayti/try',8130)
with sync_playwright() as p:
    b=p.chromium.launch();c,g,E=page(b,'ar',8107);g.wait_for_timeout(1200);print(g.evaluate("[!!document.getElementById('hBy'),hTools.innerText]"),E);c.close()
    c=b.new_context(viewport={'width':390,'height':800},device_scale_factor=2);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)));g.on('response',lambda r:E.append(r.url) if r.status>399 and 'favicon' not in r.url else None);g.goto('http://127.0.0.1:8130/index.html');g.wait_for_timeout(1000)
    g.evaluate("__act('gar')");g.wait_for_timeout(1300);k=lambda:g.evaluate("document.querySelector('.pt').dataset.k")
    g.click('.pt >> nth=0');g.wait_for_timeout(500);g.click('.fc >> nth=0');g.wait_for_timeout(300);r=[k()]
    for i in range(3):
        g.evaluate("document.querySelector('.pt').click()");g.wait_for_timeout(1700);r.append(k());g.wait_for_timeout(3600);r.append(k())
    g.evaluate("document.querySelector('.pt').click()");g.wait_for_timeout(1500);print(r,g.evaluate("JSON.stringify(__S)"),E)
