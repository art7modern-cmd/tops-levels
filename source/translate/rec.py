import json
A=json.load(open('rec_all.json'))
def P(l):
    d={}
    for b in open(f'rec_{l}.txt',encoding='utf8').read().split('@')[1:]:
        L=b.strip().split('\n');i,n,o=L[0].split('|')
        d[i]=(n,o,[x.strip() for x in L[1][2:].split(';')],L[2][2:].split('//'),L[3][2:])
    return d
out={}
for l in('en','de'):
    D=P(l)
    for r in A:
        n,o,I,S,T=D[r['id']]
        if len(I)!=len(r['ing']) or len(S)!=len(r['st']):print(l,r['id'],len(I),len(r['ing']),len(S),len(r['st']))
        out.setdefault(l,{})[r['id']]={'n':n,'o':o,'ing':I,'st':S,'tip':T}
json.dump(out,open('rec_tr.json','w'),ensure_ascii=False)
