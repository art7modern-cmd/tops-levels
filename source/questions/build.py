# يبني modules/more.js من ملفات الأسئلة: python3 build.py
import json,os
H=os.path.dirname(os.path.abspath(__file__));rd=lambda f:[l.rstrip('\n') for l in open(H+'/'+f,encoding='utf8') if l.strip()]
q=[];c=None
for l in rd('q_ar.txt'):
    if l[0]=='#':c=l[1:];continue
    p=l.split('|');q.append([c,int(p[0]),p[1],p[2],p[3].split(';')]+([p[4]] if len(p)>4 and p[4] else []))
e={}
for l in rd('emoji_ar.txt'):
    if l[0]=='#':c=l[1:];e[c]=[];continue
    p=l.split('|');e[c].append([int(p[0]),p[1],p[2],p[3].split(';')]+([p[4]] if len(p)>4 and p[4] else []))
f={}
for l in rd('flags.txt'):
    if l[0]=='#':c=l[1:];f[c]=[];continue
    f[c].append(l.split('|'))
cap=[[p[0],p[1],p[2],p[3].split(';'),p[4]] for p in (l.split('|') for l in rd('caps.txt'))]
m=[]
for l in rd('match_ar.txt'):
    t,r=l.split('|');m.append([t,[x.split('=') for x in r.split(';')]])
D=json.dumps({'q':q,'e':e,'f':f,'c':cap,'m':m},ensure_ascii=False,separators=(',',':'))
s=open(H+'/logic.js',encoding='utf8').read().replace('/*DATA*/null',D)
open(H+'/../../modules/more.js','w',encoding='utf8').write(s)
print(len(q),{k:len(v) for k,v in e.items()},{k:len(v) for k,v in f.items()},len(cap),len(m),len(s.encode())//1024,'KB')
