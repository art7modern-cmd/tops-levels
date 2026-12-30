# قائمة ملفات لعبة التلفزيون (docs/tv/files.txt) يلي بيقراها التطبيق (TvFiles.java). بتشتغل لحالها من bump.sh
import os,re,hashlib
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../docs')
L=[]
for r,_,F in os.walk(D+'/tv'):
    for f in F:
        if f!='files.txt':L.append(os.path.relpath(os.path.join(r,f),D))
L+=['fonts/BalooBhaijaan2-Bold.ttf','fonts/BalooBhaijaan2-ExtraBold.ttf','picks/img/hero_bg.webp','img/icon.png']
L+=['img/dish/'+f for f in os.listdir(D+'/img/dish')]
def k(p):
    if re.search(r'\.(mp3|mp4)$',p) or p.startswith('img/dish/'):return 2
    if re.match(r'tv/(index\.html|ver\.txt|(net|rounds|pad)\.js|[^/]*\.webp|ch/.*)$',p) or p[:3]!='tv/':return 0
    return 1
O=[open(D+'/tv/ver.txt').read().strip()];n=[0,0,0]
for p in sorted(L):
    assert re.fullmatch(r'[A-Za-z0-9_./-]+',p),p
    b=open(D+'/'+p,'rb').read();n[k(p)]+=len(b);O.append(f'{k(p)} {len(b)} {hashlib.sha256(b).hexdigest()[:24]} /{p}')
open(D+'/tv/files.txt','w').write('\n'.join(O)+'\n');print('files.txt',len(L),[x//1024 for x in n],'KB')
