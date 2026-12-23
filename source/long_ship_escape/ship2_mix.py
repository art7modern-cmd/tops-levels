import subprocess,wave,numpy as np,sys
sys.path.insert(0,'/home/claude/museum')
import ship2 as S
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
ev=[(.1,'whoosh',.35)]+[(.75+.2*i,'click',.2) for i in range(7)]+[(2.3,'whoosh',.35),(S.T_K+.3,'hit',.25),(v(1.6),'card',.45)]
ev+=[(v(3.17)+.22*i,'pop',.4) for i in range(4)]+[(v(4.75),'whoosh',.3),(v(6.24),'hit',.3),(v(8.85),'hit',.35)]+[(x+.1,'whoosh',.22) for x in S.SP]
ev+=[(v(22.62)+.1*i,'card',.35) for i in range(4)]+[(S.C0+i,('tick','tock')[i%2],.7) for i in range(10)]
ev+=[(v(29.09),'hit',.45),(v(29.2),'flute',.35),(S.T_OFF+.3,'whoosh',.35),(S.T_OFF+.6,'card',.5),(v(35.26),'err',.3),(v(36.6),'whoosh',.25),(v(38.13),'bell',.4)]
ev+=[(S.T_RUN,'wow',.6),(S.T_RUN+.35,'bigw',.5),(S.T_RUN+.5,'chain',.2),(S.T_KEY+.45,'bell',.4),(S.T_KEY+.72,'card',.3),(S.T_KEY+1.1,'chime',.4),(v(43.69),'bell',.3),(v(45.2),'whoosh',.25),(v(44.9)+.75,'bell',.35),(v(46.23),'whoosh',.3),(v(48.06),'hit',.45),(v(50.04)+.55,'cine',.4)]
for e in ev: put(*e)
# sea and storm: the sound of his own ship clip, looped with crossfades
c=rd('clip.wav')[int(.4*SR):int(7.9*SR)];c/=abs(c).max();F=int(1.2*SR);L=len(c)-F;w=np.ones(len(c));w[:F]=np.sin(np.linspace(0,np.pi/2,F));w[-F:]=np.cos(np.linspace(0,np.pi/2,F));amb=np.zeros(N+len(c)*2)
for i in range(0,N,L): amb[i:i+len(c)]+=c*w
t=np.arange(N)/SR;env=np.interp(t,[0,.3,S.T_K-.3,S.T_K+.4,END-.6,END],[0,.22,.22,.07,.07,0])
o=out[:N]+amb[:N]*env
a=S.M+'audio/'
with wave.open(a+'sx2.wav','wb') as W: W.setnchannels(1);W.setsampwidth(2);W.setframerate(SR);W.writeframes((np.clip(o,-1,1)*32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg','-y','-v','error','-i',sys.argv[1],'-i',a+'sv2.wav','-i',a+'sx2.wav','-i',D+'f033.wav','-filter_complex',
 f"[1]aformat=channel_layouts=stereo,asplit[v][k];[2]aformat=channel_layouts=stereo,volume=.8[s];[3]atrim=24:{END+24},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo,volume=.17,afade=t=in:d=0.4,afade=t=out:st={END-1.5}:d=1.5[m];[m][k]sidechaincompress=threshold=.03:ratio=4:attack=30:release=450[md];[v][s][md]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=.9:level=false,aresample=48000[o]",
 '-map','0:v','-map','[o]','-t',str(END),'-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[2]],check=True)
r=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-f','f32le','-ac','1','-ar','44100','-'],capture_output=True).stdout,np.float32)
V=r(a+'sv2.wav');X=r(sys.argv[2]);db=lambda q:round(20*np.log10(np.sqrt((q**2).mean())+1e-9),1)
for n,p,q in(('speech',v(11),v(22)),('count',S.C0+.2,S.C1-.2)):
    i,j=int(p*SR),int(q*SR);m=min(len(V),len(X));print(n,'voice',db(V[i:j]),'full',db(X[i:j]),'rest',db(X[i:min(j,m)]-V[i:min(j,m)]))
