# قصّ تسجيلات المقدّم: python3 cut.py 1=ملف.mp3 2=ملف.mp3 ...  (رقم الملف = رقمه بصفحة النصوص)
# بيقصّ عند السكوت، بيتأكد إن العدد = عدد السطور، وبيكتب docs/tv/voice/<رقم>_<سطر>.mp3 و voice.js
import sys,json,subprocess,re,os,glob
import numpy as np
R='/home/claude/tops-levels/';SR=44100;L=dict(json.load(open(R+'source/tv/voice/lines.json')));O=os.environ.get('VOUT',R+'docs/tv/voice/');os.makedirs(O,exist_ok=True)
def nz(t):
    t=re.sub('[\u064B-\u0652\u0670\u0640]','',t);t=re.sub('[^\u0621-\u064A0-9 ]',' ',t);return ' '.join(re.sub('[أإآ]','ا',t).split())
def segs(a,q0=.13):
    """مقاطع الكلام بين أي سكوت أطول من q0"""
    n=int(.01*SR);e=np.sqrt((a[:len(a)//n*n].reshape(-1,n)**2).mean(1));th=max(.006,np.percentile(e,90)*.06);o=[];s=None;q=0
    for i,v in enumerate(e>th):
        if v:
            if s is None:s=i
            q=0;l=i
        elif s is not None:
            q+=1
            if q*.01>=q0:o.append((s,l+1));s=None
    if s is not None:o.append((s,l+1))
    return [(x*.01,y*.01) for x,y in o if y-x>7],e
def align(a,lines):
    """ElevenLabs بيخلّي سكوت قصير متساوي بين الجمل وجوّاتها، فمنطابق المقاطع مع أجزاء الجمل حسب الطول"""
    S,e=segs(a);P=[(li,p.strip()) for li,t in enumerate(lines) for p in re.split('[.!؟…،:]+',t) if nz(p)]
    W=[len(re.sub('[ً-ِْ ]','',p)) for _,p in P];D=[y-x for x,y in S];rate=sum(D)/sum(W);ex=[w*rate*.9+.12 for w in W];n,m=len(P),len(S);INF=1e9
    C=np.full((n+1,m+1),INF);B={};C[0,0]=0
    for i in range(n+1):
        for j in range(m+1):
            if C[i,j]>=INF:continue
            for k in range(1,5):           # k أجزاء بمقطع واحد
                if i+k<=n and j<m:
                    c=C[i,j]+abs(np.log(D[j]/sum(ex[i:i+k])))**1.5+(k-1)*.12+sum(.18 for z in range(i,i+k-1) if P[z][0]!=P[z+1][0])
                    if c<C[i+k,j+1]:C[i+k,j+1]=c;B[i+k,j+1]=(i,j)
            for k in range(2,4):           # جزء واحد انقسم
                if i<n and j+k<=m:
                    c=C[i,j]+abs(np.log((S[j+k-1][1]-S[j][0])/ex[i]))**1.5+(k-1)*.25
                    if c<C[i+1,j+k]:C[i+1,j+k]=c;B[i+1,j+k]=(i,j)
    T=[];i,j=n,m
    if C[n,m]>=INF:return None,0
    while i or j:pi,pj=B[i,j];T.append((pi,i,pj,j));i,j=pi,pj
    pos=[None]*n
    for pi,i,pj,j in reversed(T):
        x,y=S[pj][0],S[j-1][1]
        if i-pi==1:pos[pi]=(x,y);continue
        t=x;tot=sum(ex[pi:i]);acc=0
        for z in range(pi,i-1):            # منقسم عند أهدى نقطة قريبة من المتوقع
            acc+=ex[z];g=x+(y-x)*acc/tot;w=.3*min(ex[z],ex[z+1])+.12;lo,hi=int((g-w)*100),int((g+w)*100);es=np.convolve(e,np.ones(5)/5,'same');c=(lo+int(np.argmin(es[lo:hi]+np.abs(np.arange(lo,hi)-g*100)*1e-4)))/100;pos[z]=(t,c);t=c
        pos[i-1]=(t,y)
    R0=[]
    for li in range(len(lines)):
        q=[p for p,(l,_) in zip(pos,P) if l==li];R0.append((q[0][0],q[-1][1]))
    return R0,C[n,m]/n
for g in sys.argv[1:]:
    k,f=g.split('=',1);a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32);Q,co=align(a,L[k])
    if not Q:print('ملف',k,'ما تطابق');continue
    print(f'ملف {k}: خطأ التطابق {co:.2f}'+('  !! راجعه' if co>.25 else ''))
    ref=np.sqrt((a[abs(a)>.02]**2).mean())
    for i,(x,y) in enumerate(Q):
        x0=max(0 if i==0 else Q[i-1][1],x-.03);y0=min(len(a)/SR if i==len(Q)-1 else Q[i+1][0],y+.09);c=a[int(x0*SR):int(y0*SR)].copy();c=np.tanh(c*.17/ref);z=int(.012*SR);c[:z]*=np.linspace(0,1,z);z=int(.04*SR);c[-z:]*=np.linspace(1,0,z)
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','96k',f'{O}{k}_{i:02d}.mp3'],input=c.astype(np.float32).tobytes(),check=True);print(f'   {x:6.2f}-{y:6.2f} ({y-x:4.2f})  {L[k][i][:46]}')
V={nz(t):f'{k}_{i:02d}' for k,T in L.items() for i,t in enumerate(T) if os.path.exists(f'{O}{k}_{i:02d}.mp3')}
open(os.environ.get('VJS',R+'docs/tv/voice.js'),'w').write('/* بيتولّد من source/tv/voice/cut.py */\nvar VP='+(json.dumps(V,ensure_ascii=False,separators=(',',':')) if V else 'null')+';\n');print(len(V),'تسجيل')
