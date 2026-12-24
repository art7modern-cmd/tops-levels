import os,sys
from playwright.sync_api import sync_playwright
A='file:///home/claude/tops-levels/';W='file:///home/claude/w/raw/'
X=[('home','#5cb8ff','#2a78e0','Spiele & Rätsel für alle!','Spiel, gewinn und steig in der Liga auf 🏆','Games & riddles for all!','Play, win and climb the league 🏆'),
('case','#5fd08c','#1f9a55','Familienrätsel','Such, tippe und finde das Geheimnis 🔍','Family Riddles','Search, tap and find the secret 🔍'),
('juice0','#12b5ad','#067f86','Tetas Säfte','Jede Farbe in ihre Flasche 🧃','Teta’s Juices','One colour in every bottle 🧃'),
('quiz','#b085ff','#6f43d6','Quiz-Zeit','Wissen, Geschichte, Tiere und mehr 🧠','Quiz Time','Science, history, animals and more 🧠'),
('emoji','#ffb347','#f07d12','Emoji-Rätsel','Errätst du die Geschichte? 😜','Guess the Emoji','Can you guess the story? 😜'),
('flag','#ff7f7f','#dd3b4b','Rate das Land','Flaggen und Hauptstädte 🌍','Guess the Country','Flags and capitals 🌍'),
('arcade','#ff86bd','#d93a86','Schnelle Spiele','Mit täglichem Gehirntraining 🎮','Quick Games','With a daily brain workout 🎮'),
('kids','#4fd0b0','#17876c','Kinderecke','Wudu und Gebet mit Jiddo 🕌','Kids’ Corner','Wudu and prayer with Jiddo 🕌')]
CSS="@font-face{font-family:B;src:url(%ssite/BalooBhaijaan2-ExtraBold.ttf);font-weight:800}@font-face{font-family:B;src:url(%ssite/BalooBhaijaan2-Bold.ttf);font-weight:700}*{margin:0;box-sizing:border-box}body{font-family:B;overflow:hidden}"%(A,A)
import glob
f=glob.glob('/home/claude/tops-levels/**/BalooBhaijaan2-ExtraBold.ttf',recursive=True)[0];CSS=CSS.replace(A+'site/','file://'+os.path.dirname(f)+'/')
def phone(k,l,c1,c2,t,s):
    return f'''<style>{CSS}body{{width:1080px;height:1920px;background:radial-gradient(circle at 18% 8%,{c1},{c2} 85%);color:#fff;text-align:center}}
h1{{font-weight:800;font-size:92px;line-height:1.1;padding-top:78px;text-shadow:0 7px 0 #0003;white-space:nowrap}}p{{font-weight:700;font-size:45px;margin-top:12px;text-shadow:0 3px 0 #0002;white-space:nowrap}}
.ph{{position:absolute;left:150px;top:356px;width:780px;height:1456px;border:14px solid #162048;border-radius:58px;overflow:hidden;box-shadow:0 26px 60px #0006}}.ph img{{width:100%;height:100%;object-fit:cover;object-position:top;display:block}}</style><h1>{t}</h1><p>{s}</p><div class=ph><img src="{W}{l}_{k}.png"></div>'''
def feat(l,t,s):
    a=A+'android/app/src/main/assets/'
    return f'''<style>{CSS}body{{width:1024px;height:500px;background:repeating-conic-gradient(from 0deg at 50% 115%,#ffffff14 0 6deg,transparent 6deg 12deg),radial-gradient(circle at 30% 30%,#6cc4ff,#2470dc);color:#fff;position:relative}}
.lg{{position:absolute;left:70px;top:34px;width:300px;filter:drop-shadow(0 8px 10px #0004)}}.t{{position:absolute;left:40px;top:334px;width:400px;text-align:center;font-weight:800;font-size:39px;line-height:1.12;text-shadow:0 4px 0 #0003}}.s{{position:absolute;left:40px;top:428px;width:400px;text-align:center;font-weight:700;font-size:21px}}
.f{{position:absolute;right:0;bottom:0;transform:scaleX(-1);height:470px;max-width:590px;object-fit:contain;object-position:bottom left;filter:drop-shadow(0 8px 10px #0003)}}</style><img class=lg src="{a}logo_en.webp"><div class=t>{t}</div><div class=s>{s}</div><img class=f src="{a}family_selfie.webp">'''
from PIL import Image
S=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for i,l in enumerate(('de','en')):
        d='store_'+{'de':'Deutsch','en':'English'}[l];os.makedirs(d,exist_ok=True)
        g=b.new_page(viewport={'width':1080,'height':1920})
        for n,x in enumerate(X,1):
            open('_s.html','w').write('<meta charset=utf8>'+phone(x[0],l,x[1],x[2],x[3+2*i],x[4+2*i]));g.goto('file:///home/claude/w/_s.html');g.wait_for_timeout(350)
            m=g.evaluate("[...document.querySelectorAll('h1,p')].map(e=>{const r=document.createRange();r.selectNodeContents(e);return Math.round(r.getBoundingClientRect().width)})")
            if max(m)>1040:print('واسع',l,x[0],m)
            o=f'{d}/{n}_{x[0]}.png';g.screenshot(path=o);Image.open(o).convert('RGB').save(o);S.append(o)
        g.set_viewport_size({'width':1024,'height':500})
        T=[('Rätselspaß für die ganze Familie','Quiz • Rätsel • Gehirntraining'),('Riddle fun for the whole family','Quiz • Riddles • Brain games')][i]
        open('_s.html','w').write('<meta charset=utf8>'+feat(l,*T));g.goto('file:///home/claude/w/_s.html');g.wait_for_timeout(400);o=f'{d}/feature_1024x500.png';g.screenshot(path=o);Image.open(o).convert('RGB').save(o);S.append(o)
W=Image.new('RGB',(8*228,2*405+260),'white')
q=[x for x in S if 'feature' not in x]
for i,s in enumerate(q):W.paste(Image.open(s).resize((225,400)),((i%8)*228,(i//8)*405))
for i,s in enumerate([x for x in S if 'feature' in x]):W.paste(Image.open(s).resize((512,250)),(i*520,812))
W.save('sheet.png')
