# العربي على النسخة القديمة 8102 والمنشورة 8107: الوصفات والمكتبة ما تغيّروا
import lt
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    for port in(8102,8107):
        c,g,E=lt.page(b,'ar',port);g.evaluate("go('kitchen')");g.wait_for_timeout(500)
        print(port,g.evaluate("[RECIPES.length,RECIPES.filter(r=>r.online).map(r=>r.n+'|'+r.ing[0][2]+'|'+!!r._img),localStorage.tops_lang_ar||'']"),E)
        g.evaluate("openMak()");g.wait_for_timeout(2500);f=g.frames[-1];f.evaluate("openLib('read')");g.wait_for_timeout(400)
        print(f.evaluate("libB.innerText")[:300].replace('\n','|'),f.evaluate("document.querySelectorAll('#libB .ent').length"));c.close()
