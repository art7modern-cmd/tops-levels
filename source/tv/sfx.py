# أصوات لعبة التلفزيون. المصادر كلها مسموحة للاستخدام التجاري:
#  - آلات مسجّلة: FluidR3 GM (Frank Wen، رخصة MIT)  apt install fluidsynth fluid-soundfont-gm
#  - تسجيلات: npm game-sound-effects، ملفات CC0 (Kenney, OpenGameArt, Freesound)
# بلا أي صوت إلكتروني
import subprocess,mido,numpy as np,os
SR=44100;K='/tmp/sfx/game-sound-effects/package/public/sounds/';O='/home/claude/tops-levels/docs/tv/sfx/';T='/tmp/sfx/'
TR,TB,HN,BR,TI,GL,HA,MA,XY,ST,PZ,TU,MT,CE=56,57,60,61,47,9,46,12,13,48,45,58,59,8
def band(notes,tail=1.2):
    """notes: (آلة أو 'd' للإيقاع, نوتة, بداية, مدة, قوة)"""
    m=mido.MidiFile(ticks_per_beat=1000);t=mido.MidiTrack();m.tracks.append(t);t.append(mido.MetaMessage('set_tempo',tempo=1000000))
    ps=[];ev=[]
    for p,n,s,d,v in notes:
        if p=='d':c=9
        else:
            if p not in ps:ps.append(p);ev.append((0,-1,mido.Message('program_change',channel=ps.index(p)+(ps.index(p)>=9),program=p)))
            c=ps.index(p);c+=c>=9
        s+=.02;ev+=[(s,1,mido.Message('note_on',channel=c,note=n,velocity=v)),(s+d,0,mido.Message('note_off',channel=c,note=n))]
    ev.sort(key=lambda e:(e[0],e[1]));l=0
    for s,_,x in ev:k=round(s*1000);t.append(x.copy(time=k-l));l=k
    t.append(mido.MetaMessage('end_of_track',time=round(tail*1000)));m.save(T+'x.mid')
    subprocess.run(['fluidsynth','-ni','-q','-g','.7','-R','1','-C','0','-r',str(SR),'-F',T+'x.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',T+'x.mid'],check=True,capture_output=True);return rd(T+'x.wav')
def rd(f,a=0,d=None,rate=1):
    f=f if f[0]=='/' else K+f+'.mp3';c=['ffmpeg','-v','error','-ss',str(a),'-i',f]+(['-t',str(d)] if d else [])+['-af',f'asetrate={int(SR*rate)},aresample={SR}' if rate!=1 else 'anull','-ac','1','-ar',str(SR),'-f','f32le','-']
    if rate!=1:c[c.index('-af')+1]=f'aresample={SR},asetrate={int(SR*rate)},aresample={SR}'
    return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).copy()
def lv(x,g):return x/max(1e-6,abs(x).max())*g
def fo(x,d,i=0):
    n=min(len(x),int(d*SR));x=x.copy();x[-n:]*=np.linspace(1,0,n)**1.5
    if i:n=int(i*SR);x[:n]*=np.linspace(0,1,n)
    return x
def mix(*L):
    n=max(int(a*SR)+len(x) for a,x in L);o=np.zeros(n)
    for a,x in L:o[int(a*SR):int(a*SR)+len(x)]+=x
    return o
def out(nm,x,g=.9,br='64k'):
    e=np.where(abs(x)>.004*abs(x).max())[0];x=fo(lv(x[max(0,e[0]-100):e[-1]],g),.05);x=np.tanh(x*1.1)/np.tanh(1.1)*g/max(g,.01)*1
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a',br,O+nm+'.mp3'],input=x.astype(np.float32).tobytes(),check=True);print(nm,round(len(x)/SR,2),os.path.getsize(O+nm+'.mp3')//1024,'KB',round(20*np.log10(np.sqrt((x**2).mean())),1))
def ch(p,N,s,d,v):return[(p,n,s,d,v) for n in N]
if __name__=='__main__':
    app=rd('opengameart/applause-1');cr=rd('opengameart/crowd-1')
    # دخول الشعار: هوا، ضربة تيمباني، نحاسيات، لمعة
    out('logo',mix((0,lv(fo(rd('opengameart/whoosh-4'),.3,.15),.4)),(.15,lv(band([(TI,36,0,1,120),(TI,43,0,1,100),('d',49,0,1.5,92),('d',35,0,.3,120)]+ch(BR,[48,55,60,64],.0,.14,96)+ch(BR,[53,60,65,69],.18,.14,100)+ch(BR,[55,62,67,71],.36,.14,104)+ch(BR,[60,64,67,72],.56,1.0,112)+[(TR,79,.56,1.0,104),(TI,36,.56,1,115),('d',57,.56,1.8,90)]+[(GL,84+n,.72+i*.055,.5,84) for i,n in enumerate([0,4,7,12,16,19,24])],1.6),1)),(1.9,lv(band([(HA,72+n,i*.05,1,84) for i,n in enumerate([0,4,7,12,16,19,24])]+[(GL,96,.36,1.2,90),(GL,100,.42,1.2,84),(GL,103,.48,1.4,90)],1),.42))),br='80k')
    # افتتاحية العيلة: نزلة الشعار ثم لحن مرح، كل شخصية على ضربة (2.7 .. 5.2)، توبس 6.2، الختام 10.2
    X=[(XY,n,t,.14,104) for t,n in[(2.7,72),(3.2,74),(3.7,76),(4.2,77),(4.7,79),(5.2,84)]]+[(TI,36+k%2*5,2.7+k*.5,.3,96) for k in range(6)]+[(GL,n+12,t,.4,84) for t,n in[(2.7,72),(3.2,74),(3.7,76),(4.2,77),(4.7,79),(5.2,84)]]
    for k,(b,N) in enumerate([(36,[60,64,67]),(43,[59,62,67]),(41,[60,65,69]),(43,[59,62,65]),(36,[60,64,67]),(41,[60,65,69]),(43,[59,62,67]),(36,[60,64,67])]):
        t=2.2+k if k<4 else 6.2+(k-4)
        X+=[(PZ,b+12,t,.2,104),(PZ,b+19,t+.5,.2,96)]+ch(PZ,N,t+.25,.15,84)+ch(PZ,N,t+.75,.15,84)+[('d',39,t+.25,.1,70),('d',39,t+.75,.1,74)]
    for t,n,d in[(6.2,84,.25),(6.45,79,.25),(6.7,84,.25),(6.95,88,.25),(7.2,86,.25),(7.45,84,.25),(7.7,81,.45),(8.2,83,.25),(8.45,79,.25),(8.7,83,.25),(8.95,86,.25),(9.2,88,.25),(9.45,86,.25),(9.7,84,.2),(9.95,86,.2)]:X+=[(TR,n-12,t,d*.85,102),(XY,n,t,d*.7,96),(HN,n-24,t,d*.85,84)]
    X+=[('d',38,5.7+i*.0625,.05,46+i*8) for i in range(8)]+[(TI,36,6.2,1,125),('d',49,6.2,1.6,104),('d',35,6.2,.3,125)]+ch(BR,[48,55,60,64],6.2,.4,112)
    X+=[('d',35,6.7+i*.5,.2,100) for i in range(7)]+[('d',54,6.2+i*.25,.1,72+i%2*14) for i in range(16)]+[('d',38,9.7+i*.0625,.05,60+i*7) for i in range(8)]
    X+=ch(BR,[48,55,60,64,67,72],10.2,1,116)+[(TR,84,10.2,1,110),(TI,36,10.2,1.2,126),('d',57,10.2,2,106),('d',49,10.2,2,96)]+[(GL,84+n,10.25+i*.05,.5,88) for i,n in enumerate([0,4,7,12,16,19,24])]
    X=[(p,n,t-2.2,d,v) for p,n,t,d,v in X]
    LG=band([(TI,36,0,1,120),(TI,43,0,1,100),('d',49,0,1.5,92),('d',35,0,.3,120)]+ch(BR,[48,55,60,64],.0,.14,96)+ch(BR,[53,60,65,69],.18,.14,100)+ch(BR,[55,62,67,71],.36,.14,104)+ch(BR,[60,64,67,72],.56,.8,112)+[(TR,79,.56,.8,104),(TI,36,.56,1,115),('d',57,.56,1.4,90)]+[(GL,84+n,.72+i*.055,.5,84) for i,n in enumerate([0,4,7,12,16,19,24])],1)
    sil=np.full(1,.2)  # حتى ما ينقصّ أول الملف
    out('intro',mix((0,sil),(0,lv(fo(rd('opengameart/whoosh-4'),.3,.15),.36)),(.15,lv(LG,.9)),(2.05,lv(fo(rd('opengameart/whoosh-5'),.05),.25)),(2.18,lv(band(X,1.6),1)),(10.2,fo(lv(app[int(1*SR):int(4*SR)],.3),2,.15)),(5.98,lv(fo(rd('opengameart/whoosh-2'),.03),.3)),(9.0,lv(fo(cr[int(3*SR):int(5.6*SR)],1.2,.9),.2))),br='96k')
    # الفوز: لحن احتفالي كامل
    f=[];q=.19
    for s,n,d in[(0,67,1),(1,67,.5),(1.5,67,.5),(2,72,1.5),(3.5,71,.5),(4,72,1),(5,76,3),(8,74,1),(9,76,1),(10,77,1),(11,74,1),(12,79,5)]:f+=[(TR,n,s*q,d*q*.92,112),(TR,n-(5 if n in(67,72,77) else 4 if n in(71,76) else 3),s*q,d*q*.92,92)]
    for s,N,d in[(0,[43,55,59,62],1.8),(2,[48,55,60,64],2.8),(5,[48,55,60,67],2.8),(8,[50,57,62,65],1.8),(10,[43,55,62,65],1.8),(12,[48,55,60,64,67],5)]:f+=ch(HN,N,s*q,d*q,92)+ch(ST,[n+12 for n in N],s*q,d*q,70)+[(TI,36 if N[0]==48 else 43 if N[0]==43 else 38,s*q,.6,112)]
    f+=[('d',38,(4+i*.25)*q*2.5,.05,40+i*4) for i in range(8)]+[('d',49,2*q,1.5,90),('d',57,12*q,2.5,104),('d',49,12*q,2.5,90)]+[(TI,36,12*q+i*.07,.1,70+i*5) for i in range(9)]+[(GL,84+n,12*q+.1+i*.06,.6,88) for i,n in enumerate([0,4,7,12,16,19,24])]
    out('win',mix((0,lv(band(f,1.8),1)),(1.9,fo(lv(app[int(1*SR):int(5.6*SR)],.34),2.2,.5)),(2.3,lv(rd('opengameart/pop-3'),.35))),br='80k')
    # ترتيب المنصّة
    out('m3',band([(TI,43,0,.5,105),(TR,67,0,.12,96),(TR,72,.15,.6,104)]+ch(HN,[55,60,64],.15,.6,84)+[('d',49,.15,1,64)]),.8)
    out('m2',band([(TI,45,0,.5,108),(TR,69,0,.12,98),(TR,74,.15,.12,100),(TR,77,.3,.65,106)]+ch(HN,[57,62,65],.3,.65,88)+[('d',49,.3,1.2,74)]),.85)
    # جواب صح / غلط
    out('good',mix((0,lv(band([(XY,72,0,.1,100),(XY,76,.07,.1,102),(XY,79,.14,.1,106),(XY,84,.21,.3,112),(GL,84,.21,.8,96),(GL,91,.21,.8,80)]+ch(TR,[72,76,79],.21,.32,84)+ch(PZ,[48,60],.0,.2,90)),1)),(.25,lv(fo(app[int(2*SR):int(3.6*SR)],.9,.15),.22))))
    out('bad',band([(MT,63,0,.2,96),(MT,62,.24,.2,94),(MT,61,.48,.75,92),(TB,51,0,.2,84),(TB,50,.24,.2,84),(TB,49,.48,.75,84),(PZ,39,.48,.4,96)],.8),.7)
    # أيقونات الجولات
    out('r_q',band([(HA,60+n+12*o,(i+o*7)*.035,.9,70+i*2) for o in range(2) for i,n in enumerate([0,2,4,5,7,9,11])]+[(HA,84,.49,1.2,100),(GL,84,.49,1,96),(GL,88,.58,1,92),(GL,91,.67,1.2,98)]+ch(ST,[60,64,67],.45,.9,60)),.8)
    out('r_g',mix((0,lv(rd('rpg-audio/metalPot1'),.8)),(.18,lv(band([(MA,60,0,.2,100),(MA,64,.11,.2,100),(MA,67,.22,.2,104),(MA,72,.33,.4,110),(GL,96,.33,1,80)]),.75)),(.1,lv(fo(rd('opengameart/cooking-3',.3,1.5),.9,.2),.22))),.8)
    out('r_d',mix((0,lv(rd('opengameart/pencil-1'),.55)),(.5,lv(band([(PZ,60,0,.2,100),(PZ,64,.13,.2,100),(PZ,67,.26,.2,100),(XY,79,.39,.2,104),(XY,84,.52,.4,110)]),.8))),.8)
    out('r_x',band([(TI,36,i*.045,.08,40+i*6) for i in range(13)]+[(TI,36,.6,1.2,124),('d',49,.6,2,104),('d',35,.6,.3,120)]+ch(BR,[55,60,64,67],.6,.12,108)+ch(BR,[56,61,65,68],.76,.12,110)+ch(BR,[57,62,66,69],.92,.85,116)+[(GL,86+n,1+i*.05,.5,84) for i,n in enumerate([0,4,7,12])],1.4),.88)
    out('r_s',band([(XY,72,0,.12,96),(XY,79,.12,.12,100),(XY,76,.24,.12,100),(XY,84,.36,.4,110),(GL,96,.36,1,84),('d',54,0,.1,80),('d',54,.24,.1,80),('d',54,.36,.3,96)]),.8)
    out('r_l',band([(PZ,45,0,.2,100),(PZ,48,.22,.2,100),(PZ,51,.44,.2,102),(PZ,50,.66,.2,102),(PZ,57,.88,.4,108),(70,57,.0,.18,84),(70,60,.22,.18,84),(70,63,.44,.18,86),(70,62,.66,.18,86),(70,69,.88,.7,94)]),.8)
    out('r_t',band([(TI,41,0,.3,110),(TI,41,.3,.3,104),(TI,41,.6,.15,108),(TI,46,.75,.15,108),(TI,48,.9,.8,120),('d',49,.9,1.4,90)]+ch(BR,[53,60,65],0,.2,100)+ch(BR,[53,60,65],.3,.2,100)+ch(BR,[60,64,67,72],.9,.8,112)),.85)
    out('r_m',band([(71,72,0,.12,96),(71,76,.12,.12,96),(71,79,.24,.12,98),(71,76,.36,.12,96),(71,84,.48,.4,104),(MA,60,0,.2,96),(MA,67,.24,.2,96),(MA,72,.48,.4,104),('d',54,.48,.2,90)]),.8)
    out('r_a',mix((0,lv(rd('opengameart/drumroll-1',0,.8),.4)),(.75,lv(band([(66,60,0,.12,96),(66,64,.12,.12,96),(66,67,.24,.12,100),(66,72,.36,.5,106),('d',49,.36,1,80),('d',38,.36,.1,100)]),.9))),.8)
    out('r_n',band([(MA,60+n,i*.08,.15,90+i*3) for i,n in enumerate([0,2,4,5,7,9,11,12])]+[(GL,96,.56,1,96),(GL,100,.62,1,88)]),.75)
    out('r_b',mix((0,lv(rd('opengameart/clock_tick-3'),.7)),(.35,lv(rd('opengameart/clock_tick-3'),.7)),(.7,lv(band([(43,36,0,.25,112),(43,37,.25,.25,112),(43,36,.5,.12,112),(43,37,.62,.12,112),(TI,36,.8,1,122),(TB,48,.8,.6,104),(TB,42,.8,.6,104)]),1))),.85)
    out('boom',mix((0,lv(band([(TI,31,0,1.4,127),(TI,36,0,1.4,127),('d',35,0,.5,127),('d',57,0,1.4,110)]),1)),(0,lv(fo(rd('opengameart/thunder-1',0,2.4),1.4),.7)),(.02,lv(rd('opengameart/pop-1'),.6))),.95)
    # أيقونات الحماس: كل وحدة إلها صوتها
    out('c0',fo(lv(rd('opengameart/whoosh-2'),.8),.05),.6)
    out('c1',band([(HA,76,0,.4,104),(HA,83,.05,.5,98)],.5),.6)
    out('c2',band([(GL,96,0,.4,104),(GL,103,.04,.5,90)],.5),.55)
    out('c3',rd('opengameart/clap-3'),.7)
    out('c4',band([(TR,72,0,.09,110),(TR,79,.09,.14,114)],.3),.55)
    out('c5',rd('opengameart/pop-3'),.7)
    # واجهة
    out('join',mix((0,lv(rd('opengameart/pop-1'),.6)),(.06,lv(band([(XY,79,0,.15,100),(XY,84,.1,.3,108),(GL,96,.1,.6,76)],.5),.9))),.7)
    out('lock',rd('impact-sounds/impactWood_light_002'),.6)
    out('tock',rd('opengameart/clock_tick-3'),.7)
    out('sw',fo(lv(rd('opengameart/whoosh-4'),1),.4,.1),.45)
    out('hit',mix((0,lv(band([(TI,40,0,.6,115),('d',35,0,.2,110)],.5),.9)),(0,lv(rd('impact-sounds/impactWood_light_000'),.4))),.75)
    out('drum',rd('opengameart/drumroll-1'),.7)
    out('board',band([(MA,60+n,i*.07,.2,88+i*3) for i,n in enumerate([0,4,7,12,16,19,24])]+[(GL,96,.49,1,88)]),.7)
    out('clap',fo(app[int(1*SR):int(4.6*SR)],1.6,.12),.6)
    out('crowd',fo(cr[int(2*SR):int(11*SR)],1,.4),.5,'48k')
