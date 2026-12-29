# قصّ تسجيلات المقدّم: python3 cut.py 1=ملف.mp3 2=ملف.mp3 ...  (رقم الملف = رقمه بصفحة النصوص)
# بيقصّ عند السكوت، بيتأكد إن العدد = عدد السطور، وبيكتب docs/tv/voice/<رقم>_<سطر>.mp3 و voice.js
import sys,json,subprocess,re,os,glob
import numpy as np
R='/home/claude/tops-levels/';SR=44100;L=dict(json.load(open(R+'source/tv/voice/lines.json')));O=R+'docs/tv/voice/';os.makedirs(O,exist_ok=True)
def nz(t):
    t=re.sub('[\u064B-\u0652\u0670\u0640]','',t);t=re.sub('[^\u0621-\u064A0-9 ]',' ',t);return ' '.join(re.sub('[أإآ]','ا',t).split())
def segs(a,gap):
    n=int(.02*SR);e=np.sqrt((a[:len(a)//n*n].reshape(-1,n)**2).mean(1));on=e>max(.008,np.percentile(e,95)*.045);o=[];s=None;q=0
    for i,v in enumerate(on):
        if v:
            if s is None:s=i
            q=0;l=i
        elif s is not None:
            q+=1
            if q*.02>=gap:o.append((s,l));s=None
    if s is not None:o.append((s,l))
    return [(max(0,x-3)*n,(y+6)*n) for x,y in o if y-x>4]
for g in sys.argv[1:]:
    k,f=g.split('=',1);a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32);N=len(L[k]);ok=None
    for gap in [x/100 for x in range(140,24,-4)]:
        S=segs(a,gap)
        if len(S)==N:ok=S;break
        if len(S)>N:break
    if not ok:print(f'ملف {k}: بدنا {N} جملة، وطلع {len(S)} عند سكوت {gap}. بدو قصّ باليد:',[(round(x/SR,1),round(y/SR,1)) for x,y in S]);continue
    for i,(x,y) in enumerate(ok):
        c=a[x:y].copy();r=np.sqrt((c[abs(c)>.02]**2).mean());c=np.tanh(c*.16/r)
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','64k',f'{O}{k}_{i:02d}.mp3'],input=c.astype(np.float32).tobytes(),check=True)
    print(f'ملف {k}: {N} جملة ✓')
V={nz(t):f'{k}_{i:02d}' for k,T in L.items() for i,t in enumerate(T) if os.path.exists(f'{O}{k}_{i:02d}.mp3')}
open(R+'docs/tv/voice.js','w').write('/* بيتولّد من source/tv/voice/cut.py */\nvar VP='+(json.dumps(V,ensure_ascii=False,separators=(',',':')) if V else 'null')+';\n');print(len(V),'تسجيل')
