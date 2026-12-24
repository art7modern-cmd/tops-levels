import t
from playwright.sync_api import sync_playwright
from PIL import Image
t.serve('/home/claude/w/box',8120);P='/home/claude/w/bx_'
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':800},has_touch=True);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)));n=[0]
    g.on('requestfailed',lambda r:E.append(r.url))
    def shot(k):g.screenshot(path=P+k+'.png');n[0]+=1
    def talk(m=9):
        for _ in range(m):
            g.wait_for_timeout(120)
            if g.is_visible('#say'):g.click('#say')
            else:break
    def tap(s):g.click(s,timeout=6000);g.wait_for_timeout(250)
    g.goto('http://127.0.0.1:8120/index.html');g.wait_for_timeout(800);shot('1title');tap('#go');g.wait_for_timeout(5200);talk();g.wait_for_timeout(300);shot('2knock');tap('#dr');g.wait_for_timeout(2600);shot('2door');talk();tap('#dbx');g.wait_for_timeout(900);g.wait_for_timeout(1500);shot('3liv');talk()
    tap('#bx');talk();shot('4note');tap('.x');tap('#clk');talk();shot('5clock');tap('.x');tap('#cab');tap('#mt');shot('6draw');talk();tap('.x')
    tap('#rooms [data-k=hall]');shot('7hall');tap('#sec');talk();g.mouse.move(173,535);g.mouse.wheel(0,-100);[g.mouse.wheel(0,-100) for _ in range(6)];g.wait_for_timeout(200);shot('7zoom');tap('#sec');shot('7sec');talk();print('zoom',g.evaluate('__S.sec'));tap('#zm');tap('#strs');talk()
    for i in range(10):
        g.click('#up');g.wait_for_timeout(300)
        if i==5:shot('8st')
    g.wait_for_timeout(2300);shot('9cat');talk();g.wait_for_timeout(500);talk();shot('10mir');talk();tap('.x')
    tap('#rooms [data-k=kit]');shot('11kit');tap('#ket');talk();tap('#bag [data-k=matches]');tap('#ket');g.wait_for_timeout(3800);talk();shot('12boil');tap('#bag [data-k=mirror]');tap('#ket');g.wait_for_timeout(3900);shot('13fog');talk()
    tap('#rooms [data-k=living]');tap('#bx');talk();tap('#try')
    def setd(v):
        for i in range(3):
            while g.inner_text(f'.dial div:nth-child({i+1}) span')!=str(v[i]):g.click(f'.dial div:nth-child({i+1}) button')
    setd([5,4,7]);tap('#ok');shot('14dial');talk();setd([2,4,7]);tap('#ok');g.wait_for_timeout(1700);talk();g.wait_for_timeout(200);talk();shot('15photo');tap('#fl');g.wait_for_timeout(2200);shot('16back');talk();g.wait_for_timeout(5000);talk();g.wait_for_timeout(2000);talk();g.wait_for_timeout(2500);shot('17end');print('ERR',E,g.evaluate('__S.open'))
import glob,re
F=sorted(glob.glob(P+'*.png'),key=lambda f:int(re.findall(r'bx_(\d+)',f)[0]));W=Image.new('RGB',(6*325,-(-len(F)//6)*667))
for i,f in enumerate(F):W.paste(Image.open(f).convert('RGB').resize((325,667)),(i%6*325,i//6*667))
W.save('/home/claude/w/bx.png')
