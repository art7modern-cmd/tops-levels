# يترجم اللغز الأونلاين ice: قاموسه داخله، والعربي نفسه
import json
R='/home/claude/tops-levels/';p=R+'levels/l7_ice/level.js';s=open(p,encoding='utf8').read()
if '_t=' in s:raise SystemExit('done')
D=[l.rstrip('\n').split('¦') for l in open('ice.txt',encoding='utf8') if l.strip()];D.sort(key=lambda d:-len(d[0]))
for a,_,_ in D:
    assert a in s,a
    s=s.replace('"'+a+'"','_t(@@'+str([d[0] for d in D].index(a))+'@@)').replace(a,'${_t(@@'+str([d[0] for d in D].index(a))+'@@)}')
for i,d in enumerate(D):s=s.replace(f'@@{i}@@',json.dumps(d[0],ensure_ascii=False))
s=s.replace('return_t(','return _t(').replace('lv:"متوسط"','lv:_t("متوسط")')
M={d[0]:{'en':d[1],'de':d[2]} for d in D};M["متوسط"]={'en':'Medium','de':'Mittel'}
s='const _t=window.tL||String;if(window.tL&&LANG!=="ar")for(const [k,v] of Object.entries('+json.dumps(M,ensure_ascii=False)+'))if(!I18N[k])I18N[k]=v;\n'+s
open(p,'w',encoding='utf8').write(s)
q=R+'levels.json';j=open(q,encoding='utf8').read().replace('"v": "2",','"v": "3",\n   "langs": ["en", "de"],');open(q,'w',encoding='utf8').write(j)
