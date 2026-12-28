# بنك أسئلة التلفزيون: q.js من source/questions + أسئلة التطبيق الأساسية + صور الأكلات
import json,re,os
R=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../..')+'/'
q=[]
for l in open(R+'source/questions/q_ar.txt',encoding='utf8'):
    l=l.strip()
    if l and l[0]!='#':
        p=l.split('|');q.append([int(p[0]),p[1],p[2]]+p[3].split(';'))
s=open(R+'android/app/src/main/assets/index.html',encoding='utf8').read();i=s.index('const Q2=');s=s[i:s.index('\n]);',i)]
for m in re.finditer(r'\["\w+",(\d),"([^"]+)","([^"]+)",\[([^\]]+)\]',s):q.append([int(m[1]),m[2],m[3]]+json.loads('['+m[4]+']'))
q=[x for x in q if len(x)==6 and len(x[1])<78 and max(map(len,x[2:]))<27 and 'حرف اللام' not in x[2]]
N={'maqluba':'مقلوبة','kabsa':'كبسة','molokhia':'ملوخية','kibbeh':'كبّة بالصينية','tawook':'شيش طاووق','tagine':'طاجين','musakhan':'مسخّن','koshari':'كشري','beans':'فاصولياء خضراء','mujaddara':'مجدّرة','peas':'بازلاء باللحمة','lentil':'شوربة عدس','harira':'حريرة','fattoush':'فتّوش','tabbouleh':'تبّولة','hummus':'حمّص','mutabbal':'متبّل','falafel':'فلافل','shakshuka':'شكشوكة','ful':'فول مدمّس','manakish':'مناقيش زعتر','fatteh':'فتّة حمّص','muhallabia':'مهلّبية','basbousa':'هريسة (بسبوسة)','luqaimat':'لقيمات','ruzbhalib':'رز بحليب','yalanji':'ورق عنب','w_alfredo':'باستا ألفريدو','w_lasagna':'لازانيا','w_pizza':'بيتزا','w_friedrice':'رز مقلي','w_noodles':'نودلز','w_burger':'برغر','w_crispy':'دجاج كرسبي','w_fajitas':'فاهيتا','w_crepes':'كريب بالفواكه','w_cheesecake':'تشيز كيك'}
g=[[k,v] for k,v in N.items() if os.path.exists(R+'docs/img/dish/%s.webp'%k)]
open(R+'docs/tv/q.js','w',encoding='utf8').write('var QB='+json.dumps(q,ensure_ascii=False,separators=(',',':'))+',GB='+json.dumps(g,ensure_ascii=False,separators=(',',':'))+';')
print(len(q),len(g))
