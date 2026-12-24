# يبني مكتبتي المترجمة mak_en.html / mak_de.html ويحط ترجمة القصص بـ stories.json
import re,json
R='/home/claude/tops-levels/';H=open('mak.html',encoding='utf8').read()
D=[l.rstrip('\n').split('¦') for l in open('mak.txt',encoding='utf8') if l.strip()];assert all(len(d)==3 for d in D),[d for d in D if len(d)!=3]
D.sort(key=lambda d:-len(d[0]));ST=json.load(open(R+'stories.json',encoding='utf8'))
for i,l in enumerate(('en','de')):
    T=[]
    for b in open(f'tales_{l}.txt',encoding='utf8').read().split('@')[1:]:
        h,t=b.split('\n',1);h=h.split('|');x=dict(n=h[0],a=h[1],c=h[2],e=h[3],t=t.strip())
        if len(h)>4:x['src']=h[4]
        T.append(x)
    assert len(T)==3+len(ST)
    for s,x in zip(ST,T[3:]):
        assert s['e']==x['e'];s[l]={k:v for k,v in x.items() if k!='e'}
    h=H;a=h.index('const TALES=[');z=h.index('let libTab=');h=h[:a]+'const TALES='+json.dumps(T[:3],ensure_ascii=False)+';\n'+h[z:]
    for d in D:
        if d[0] not in h:print('غير موجود',d[0])
        h=h.replace(d[0],d[1+i])
    for a,b in [('<html lang="ar" dir="rtl">',f'<html lang="{l}" dir="ltr">'),('onlineT=j.filter(x=>x&&x.n&&x.t)',f'onlineT=j.map(x=>x&&x.{l}&&Object.assign({{}},x,x.{l})).filter(x=>x&&x.n&&x.t)'),
      ('if(document.hidden&&vault){','if(document.hidden&&vault&&!window.__pick){'),
      ('function pickPhoto(cb){','function pickPhoto(cb){window.__pick=1;clearTimeout(window.__pickT);window.__pickT=setTimeout(function(){window.__pick=0},120000);addEventListener("focus",function(){setTimeout(function(){window.__pick=0},2000)},{once:true});'),
      ('f.onchange=()=>{','f.onchange=()=>{setTimeout(()=>{window.__pick=0},1500);'),('>→</button>','>←</button>'),('</style>','[dir=ltr] #nav button{font-size:14px}[dir=ltr] #toast{white-space:normal;width:max-content;max-width:86vw;text-align:center}[dir=ltr] .btn{font-size:16px}</style>')]:
        if '__pick' in b and '__pick' in H:continue
        assert a in h,a;h=h.replace(a,b,1)
    h=h.replace('"tales_on"',f'"tales_on_{l}"')
    left=[(n,re.findall(r'[^"`>\n]*[\u0621-\u064a][^"`<\n]*',x)[:3]) for n,x in enumerate(h.split('\n'),1) if re.search('[\u0621-\u064a]',x) and n>13 and not x.startswith('/*')]
    print(l,len(h),'باقي عربي:',left);open(f'mak_{l}.html','w',encoding='utf8').write(h)
json.dump(ST,open(R+'stories.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
