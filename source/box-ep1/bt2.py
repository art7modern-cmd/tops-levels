exec(open('bt.py').read().split("    g.goto(")[0].replace("P='/home/claude/w/bx_'","P='/home/claude/w/by_'").replace("with sync_playwright() as p:","with sync_playwright() as p:",1)+'''
    g.goto('http://127.0.0.1:8120/index.html');g.evaluate("localStorage.setItem('box_prog',1)");g.reload();g.wait_for_timeout(700);shot('1title');tap('#go');g.wait_for_timeout(10500);shot('2start');talk()
    tap('#bx');talk();shot('3note');tap('.x')
    tap('#rooms [data-k=bed]');g.wait_for_timeout(2300);talk();shot('4bed');tap('#car');talk();shot('5car');tap('#wkb');talk();tap('.x')
    tap('#mbx');shot('6mbox')
    for _ in range(7):g.click('#cr');g.wait_for_timeout(120)
    g.wait_for_timeout(3400);talk();g.wait_for_timeout(300)
    tap('#wrd');g.wait_for_timeout(1900);talk();shot('7ward');talk();tap('#pk');shot('8diary');[tap('#nx') for _ in range(3)];shot('9page');tap('#nx');talk()
    tap('#frm');talk();tap('#rooms [data-k=living]');tap('#bag [data-k=wk]');talk();tap('#clk');g.wait_for_timeout(2500);shot('10clock');g.wait_for_timeout(3000);talk()
    tap('#rooms [data-k=hall]');tap('#lmp');talk();g.mouse.move(195,260);[g.mouse.wheel(0,-100) for _ in range(6)];g.wait_for_timeout(200);tap('#lmp');shot('11lamp');talk();print('قطع',g.evaluate('__S.pc'))
    tap('#rooms [data-k=bed]');g.wait_for_timeout(300);tap('#frm');shot('12frame')
    B=lambda i:g.click(f'.strips button:nth-child({i+1})')
    for i in range(4):
        if g.evaluate(f'__S.up[{i}]'):B(i);B(i)
    for t in range(3):
        j=g.evaluate(f'__S.perm.indexOf({t})')
        if j!=t:B(t);B(j)
    shot('13done');g.wait_for_timeout(1700);talk();g.wait_for_timeout(300);shot('14back');talk();tap('.x');shot('14room')
    tap('#rooms [data-k=living]');tap('#bx');talk();tap('#try')
    def setw(w):
        for i in range(4):
            while g.inner_text(f'.dial div:nth-child({i+1}) span')!=w[i]:g.click(f'.dial div:nth-child({i+1}) button')
    setw('تيسن');tap('#ok');shot('15dial');talk();setw('نسيت');tap('#ok');g.wait_for_timeout(1800);talk();g.wait_for_timeout(1000);shot('16key');talk();g.wait_for_timeout(5800);talk();g.wait_for_timeout(2900);shot('17attic');g.wait_for_timeout(6500);shot('18end');print('ERR',E,g.evaluate('__S.open'),g.evaluate("localStorage.box_prog"))
'''+"import glob,re"+open('bt.py').read().split("import glob,re")[1].replace('bx_','by_').replace('bx.png','by.png'))
