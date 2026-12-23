import subprocess,wave,numpy as np,sys
sys.path.insert(0,'/home/claude/museum')
import ship1 as S
v=S.v;SR=44100;D='/home/claude/snd/';END=S.END;N=int(END*SR)
def rd(f):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+f,'-f','f32le','-ac','1','-ar','44100','-'],capture_output=True).stdout,np.float32).copy();return x
# name: file, start, end, peak position (hit lands on the event time)
Z=dict(splash=('f068',.60,2.3,.77),whoosh=('f047',.45,1.5,.94),bigw=('f046',.30,1.5,.82),hit=('f040',0,3.2,.30),tick=('ck',2.06,2.95,2.12),tock=('ck',3.08,3.95,3.14),
 pop=('f049',0,.4,.03),popL=('f054',0,.3,0),card=('f008',0,.25,.09),click=('f024',0,.3,.03),bell=('f028',0,.6,.04),flute=('f038',0,1.2,.04),err=('f037',0,.8,.02),
 wow=('f041',.2,.8,.30),chime=('f015',.15,1.1,.45),chain=('f014',.15,1.4,.48),paper=('f066',.1,.8,.40),clap=('f006',5.2,8.4,5.4),cine=('f021',.2,4.6,.61))
def get(n):
    f,a,b,p=Z[n];x=rd(f+'.wav')[int(a*SR):int(b*SR)];x=x/abs(x).max();k=int(.004*SR);x[:k]*=np.linspace(0,1,k);k=min(len(x)//3,int(.25*SR));x[-k:]*=np.linspace(1,0,k);return x,p-a
C={n:get(n) for n in Z};out=np.zeros(N+SR*5)
def put(t,n,g):
    x,p=C[n];i=int((t-p)*SR)
    if i<0: x=x[-i:];i=0
    out[i:i+len(x)]+=g*x
fx=v(9.0)+.75;g=v(19.2)
ev=[(.15,'splash',.6),(v(3.05),'whoosh',.3)]+[(v(3.25)+.22*i,'card',.4) for i in range(3)]+[(v(x),'pop',.4) for x in(4.65,5.39,6.18)]
ev+=[(S.C1a+i,('tick','tock')[i%2],.7) for i in range(5)]+[(v(9.35),'whoosh',.3),(fx,'hit',.4),(fx+.15,'splash',.4),(v(10.67),'flute',.45)]
ev+=[(S.T_TITLE+.1,'whoosh',.4),(v(17.1),'bigw',.55),(v(17.2),'hit',.6),(S.T_HALL+.1,'whoosh',.35),(v(18.65),'chime',.35),(g+.1,'hit',.4),(v(20.42),'wow',.5)]
ev+=[(S.T_MAP+.1,'whoosh',.35)]+[(p,'popL',.22) for p in S.POPS]+[(v(26.9)+.15+.2*i,'card',.4) for i in range(3)]+[(v(30.83),'err',.3),(v(31.75),'whoosh',.25)]
ev+=[(S.T_BR-.1,'whoosh',.4),(S.T_BR+.3,'hit',.25),(v(37.35),'chain',.22),(v(39.7),'whoosh',.25),(v(41.65),'card',.4),(v(45.95),'paper',.3)]+[(v(x),'pop',.35) for x in(50.48,52.47,54.48,56.80)]
ev+=[(S.C2a+i,('tick','tock')[i%2],.7) for i in range(10)]
for m,s0,d in zip(S.MOV,S.ST,S.DIG): ev+=[(s0+(i+.5)/abs(m)*(d-s0-.05),'click',.22) for i in range(abs(m))]+[(d,'bell',.35)]
ev+=[(v(65.1),'chain',.4),(v(65.15),'flute',.45),(v(65.5),'clap',.22),(v(67.38),'err',.3),(v(68.6),'whoosh',.25),(v(68.85),'chime',.4),(v(71.8),'whoosh',.25),(v(71.5)+.75,'bell',.35),(v(73.82)+.75,'cine',.35)]
for e in ev: put(*e)
# sea and storm: the sound of his own ship clip, looped with crossfades
c=rd('clip.wav')[int(.4*SR):int(7.9*SR)];c/=abs(c).max();F=int(1.2*SR);L=len(c)-F;w=np.ones(len(c));w[:F]=np.sin(np.linspace(0,np.pi/2,F));w[-F:]=np.cos(np.linspace(0,np.pi/2,F));amb=np.zeros(N+len(c)*2)
for i in range(0,N,L): amb[i:i+len(c)]+=c*w
t=np.arange(N)/SR;env=np.interp(t,[0,fx,fx+.6,S.T_TITLE,S.T_TITLE+.4,v(17),v(17.3),S.T_HALL,S.T_HALL+.4,S.T_BR,S.T_BR+.5,END-.6,END],[.40,.40,.14,.14,.4,.4,.65,.65,.06,.06,.14,.14,0])
o=out[:N]+amb[:N]*env
a=S.M+'audio/'
with wave.open(a+'sx.wav','wb') as W: W.setnchannels(1);W.setsampwidth(2);W.setframerate(SR);W.writeframes((np.clip(o,-1,1)*32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg','-y','-v','error','-i',sys.argv[1],'-i',a+'sv.wav','-i',a+'sx.wav','-i',D+'f033.wav','-filter_complex',
 f"[1]aformat=channel_layouts=stereo,asplit[v][k];[2]aformat=channel_layouts=stereo,volume=.8[s];[3]atrim=0:{END},aresample=44100,aformat=channel_layouts=stereo,volume=.17,afade=t=out:st={END-1.5}:d=1.5[m];[m][k]sidechaincompress=threshold=.03:ratio=4:attack=30:release=450[md];[v][s][md]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=.9:level=false,aresample=48000[o]",
 '-map','0:v','-map','[o]','-t',str(END),'-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[2]],check=True)
r=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-f','f32le','-ac','1','-ar','44100','-'],capture_output=True).stdout,np.float32)
V=r(a+'sv.wav');X=r(sys.argv[2]);db=lambda q:round(20*np.log10(np.sqrt((q**2).mean())+1e-9),1)
for n,p,q in(('leak speech',.2,4),('count5',9.2,13.6),('hall',S.T_HALL+.5,S.T_MAP),('bridge speech',v(47.7),v(58.9)),('count10',S.C2a+.2,S.C2b-.2),('end',v(73.9),END-1)):
    i,j=int(p*SR),int(q*SR);m=min(len(V),len(X));print(n,'voice',db(V[i:j]),'full',db(X[i:j]),'rest',db(X[i:min(j,m)]-V[i:min(j,m)]))
