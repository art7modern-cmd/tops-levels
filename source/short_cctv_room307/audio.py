import numpy as np, subprocess, wave
SR=44100; END=57.5; n=int(SR*END); D="/home/claude/cctv/"
r=np.random.RandomState(3)
def lp(x,a): 
    y=np.zeros_like(x); s=0.0
    from scipy.signal import lfilter
    return lfilter([a],[1,a-1],x)
t=np.arange(n)/SR
# rain: filtered noise + drops
rain=lp(r.randn(n),0.08)*0.5+lp(r.randn(n),0.02)*1.2
for k in r.randint(0,n-2000,1800):
    L=600; u=np.arange(L)/SR; rain[k:k+L]+=r.uniform(.05,.25)*np.sin(2*np.pi*r.uniform(1500,4000)*u)*np.exp(-u/0.004)
rain*=0.05
hum=(0.6*np.sin(2*np.pi*100*t)+0.3*np.sin(2*np.pi*200*t))*0.003
# drone pad D minor
def pad(f): return sum(np.sin(2*np.pi*f*m*t+m)/m**1.5 for m in (1,2,3,4))
dr=(pad(73.42)+0.6*pad(110.0)+0.4*pad(87.31)*(0.5+0.5*np.sin(2*np.pi*t/9)))*0.018*(0.7+0.3*np.sin(2*np.pi*t/5))
dr*=np.clip(t/2.0,0,1)
mus=np.zeros(n)
def add(t0,x,g):
    i=int(t0*SR)
    if i<n: s=x[:n-i]; mus[i:i+len(s)]+=g*s
def piano(f,d=2.5):
    L=int(SR*d);u=np.arange(L)/SR
    return (np.sin(2*np.pi*f*u)+0.4*np.sin(4*np.pi*f*u)+0.15*np.sin(6*np.pi*f*u))*np.exp(-u/0.7)*np.minimum(1,u/0.004)
notes=[293.66,349.23,440.0,415.30,293.66,349.23,523.25,466.16]
bt=1.15
for k in range(int(45/bt)):
    tt=1.0+k*bt
    if 44.9<tt: break
    add(tt,piano(notes[k%8]*(0.5 if k%4==0 else 1)),0.05 if k%2==0 else 0.03)
def noiseburst(d,g):
    L=int(SR*d);u=np.arange(L)/SR;x=r.randn(L);x=np.round(x*3)/3
    return x*np.exp(-u/(d/3))*g
cuts=[0,5.0,8.27,12.41,17.21,20.09,23.35,28.16,33.12,37.61,39.16,41.01,45.05,49.26,51.75]
for c in cuts: add(c,noiseburst(0.25,0.18),1)
add(16.75,noiseburst(0.5,0.35),1)
# rewind whirr
L=int(SR*4.2);u=np.arange(L)/SR;add(45.05,np.sin(2*np.pi*(300+500*np.sin(2*np.pi*3*u))*u)*0.04*np.minimum(1,u/0.2)+lp(r.randn(L),0.3)*0.05,1)
# elevator ding
def ding(f):
    L=int(SR*1.4);u=np.arange(L)/SR;return (np.sin(2*np.pi*f*u)+0.5*np.sin(2*np.pi*f*2.76*u))*np.exp(-u/0.4)
add(35.55,ding(1046.5),0.25); add(34.6,ding(880)*0.0,0)
# floor ticks
for tt in (34.6,35.55): add(tt,noiseburst(0.03,0.15),1)
# boom + heartbeat
def boom():
    L=int(SR*2.5);u=np.arange(L)/SR;return np.sin(2*np.pi*(38+60*np.exp(-u/0.08))*u)*np.exp(-u/0.7)
add(51.75,boom(),0.7); add(12.41,boom(),0.35)
def beat():
    L=int(SR*0.25);u=np.arange(L)/SR;return np.sin(2*np.pi*(55+30*np.exp(-u/0.02))*u)*np.exp(-u/0.07)
for k in range(6): tt=52.6+k*0.75; add(tt,beat(),0.5); add(tt+0.22,beat(),0.35)
# snore
L=int(SR*1.4);u=np.arange(L)/SR;add(37.7,lp(r.randn(L),0.05)*np.sin(np.pi*u/1.4)**2*0.25,1)
# quiet music under voice slightly; end fade
bed=rain*1.3+hum+dr*1.2+mus*0.45
fade=np.clip((END-t)/1.2,0,1); bed*=fade
subprocess.run(["ffmpeg","-y","-v","error","-i",D+"in/voice.mp3","-ac","1","-ar",str(SR),D+"out/voice.wav"],check=True)
with wave.open(D+"out/voice.wav") as w: v=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
vv=np.zeros(n); vv[:min(n,len(v))]=v[:n]
act=np.convolve((np.abs(vv)>0.02).astype(float),np.ones(int(SR*0.3))/int(SR*0.3),'same'); duck=1-0.45*np.clip(act*3,0,1)
g=0.95/np.abs(vv).max(); g=min(g,2.0); print('vgain',g)
mix=vv*g+(rain*1.3+hum+dr*1.2)*duck*fade+mus*0.45*fade
mix=mix/max(1.0,np.abs(mix).max()/0.98)
with wave.open(D+"out/mix.wav","wb") as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes())
rm=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
print("voice",rm(vv[:int(56*SR)]),"bed",rm(bed),"rain",rm(rain),"dr",rm(dr),"mus",rm(mus),"peak",np.abs(mix).max())
