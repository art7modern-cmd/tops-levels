from lt import *
from PIL import Image
t.serve('/home/claude/w/bayti/try',8130)
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':800},device_scale_factor=2);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)));g.goto('http://127.0.0.1:8130/index.html');g.wait_for_timeout(1000);g.screenshot(path='q0.png')
    for q in('mill','pond','fountain','lemontree'):g.click('#dock [data-k=shop]');g.wait_for_timeout(350);g.evaluate("q=>document.querySelector('.fc[data-i='+q+']').click()",q);g.wait_for_timeout(700)
    g.wait_for_timeout(700);g.screenshot(path='q1.png');g.click('#dock [data-k=arr]');g.wait_for_timeout(2400);g.screenshot(path='q2.png');g.click('#done');g.wait_for_timeout(300);g.click('#dock [data-k=bask]');g.wait_for_timeout(500);g.screenshot(path='q3.png');print(E)
    o=Image.new('RGB',(1590,800))
    for i in range(4):o.paste(Image.open(f'q{i}.png').convert('RGB').resize((390,800)),(i*400,0))
    o.save('q.png')
