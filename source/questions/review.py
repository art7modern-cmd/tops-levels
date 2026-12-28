# صفحة مراجعة الأسئلة لأحمد → /home/claude/w/review/index.html
import html,os
H=os.path.dirname(os.path.abspath(__file__));e=html.escape
N={'din':'🕌 ديني (راجعها أول شي)','sci':'🔬 علوم','geo':'🌍 جغرافيا','his':'📜 تاريخ','spo':'⚽ رياضة','ani':'🐾 حيوانات','math':'🧮 رياضيات وألغاز','gen':'💡 ثقافة عامة'}
M={'food':'أكلات','job':'مهن','place':'بلاد ومدن','prov':'أمثال','story':'قصص','thing':'أشياء وأماكن','word':'كلمات مركّبة (قسم جديد)','sport':'رياضات (قسم جديد)'}
def rd(f):
    o={}
    for l in open(H+'/'+f,encoding='utf8'):
        l=l.strip()
        if not l:continue
        if l[0]=='#':c=l[1:];o[c]=[]
        else:o[c].append(l.split('|'))
    return o
n=0;b=''
for f,T,pre in(('q_ar.txt',N,''),('emoji_ar.txt',M,'😜 ')):
    for k,L in rd(f).items():
        r=''
        for p in L:
            n+=1;r+=f'<li id="n{n}"><i>{n}</i><div><p class="{"em" if pre else ""}">{e(p[1])}</p><b>{e(p[2])}</b> <span>{e(" · ".join(p[3].split(";")))}</span>'
            if len(p)>4 and p[4]:r+=f'<small>💡 {e(p[4])}</small>'
            if len(p)>5 and p[5]:r+=f'<small class="s">المصدر: {e(p[5])}</small>'
            r+='</div></li>'
        b+=f'<details{" open" if k=="din" else ""}><summary>{pre}{T[k]} <em>{len(L)}</em></summary><ol>{r}</ol></details>'
os.makedirs('/home/claude/w/review',exist_ok=True)
open('/home/claude/w/review/index.html','w',encoding='utf8').write('''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>أسئلة توبس الجديدة: للمراجعة</title><style>
:root{--bg:#eef5ff;--c:#fff;--t:#162048;--m:#5d6890;--g:#177a3c;--l:#d5deef;color-scheme:light}
@media(prefers-color-scheme:dark){:root{--bg:#10172f;--c:#1b2447;--t:#eef2ff;--m:#a9b4da;--g:#6fdc92;--l:#303b68;color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--t);font:17px/1.65 system-ui,"Segoe UI",Tahoma,sans-serif}main{max-width:720px;margin:auto;padding:22px 16px 60px}h1{font-size:26px;margin:0 0 4px}header p{color:var(--m);margin:0 0 18px}
details{background:var(--c);border-radius:14px;margin:10px 0}summary{cursor:pointer;padding:14px 16px;font-weight:700;font-size:19px}summary em{font-style:normal;color:var(--m);font-weight:400}
ol{list-style:none;margin:0;padding:0 16px 8px}li{display:flex;gap:12px;border-top:1px solid var(--l);padding:11px 0}li i{font-style:normal;color:var(--m);min-width:34px}li div{min-width:0}p{margin:0;font-weight:600}.em{font-size:28px;line-height:1.4}li b{color:var(--g)}li span{color:var(--m)}small{display:block;font-size:15px;color:var(--m)}.s{color:var(--t)}
</style></head><body><main><header><h1>الأسئلة الجديدة</h1><p>'''+str(n)+''' سؤالًا. الجواب الصحيح بالأخضر، وبجانبه الخيارات الخاطئة. إذا في سؤال ما عجبك، ابعت رقمه.</p></header>'''+b+'</main></body></html>')
print(n)
