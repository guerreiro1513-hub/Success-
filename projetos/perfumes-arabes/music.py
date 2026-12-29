"""Trilha ORIGINAL sintetizada (Hijaz em Re, 90 BPM, compasso 6/4) + SFX sintetizados. Nenhum sample de terceiros."""
import numpy as np, subprocess
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000; D=24.0; N=int(D*SR); B=60/90; rng=np.random.default_rng(90)
f=lambda m:440*2**((m-69)/12)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
lp=lambda x,a:sosfilt(butter(2,a,'low',fs=SR,output='sos'),x)
hp=lambda x,a:sosfilt(butter(2,a,'high',fs=SR,output='sos'),x)
bus={k:np.zeros((N,2)) for k in('oud','perc','bass','pad','sfx')}
def put(b,x,t,g=1,pan=0):
    i=int(round(t*SR))
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)]; l,r=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)
    bus[b][i:i+len(x)]+=np.stack([x*l,x*r],1)*g*1.3
def pluck(m,d=1.6,br=.5):
    p=SR/f(m); L=int(p); n=int(d*SR); e=lp(rng.uniform(-1,1,L),2200+3500*br)
    k=int(L*.18); e=e-np.roll(e,k)             # ponto de ataque da palheta
    y=np.zeros(n+1); y[:L]=e
    from math import exp
    g=.9965-.0009*(m-50)/12
    for a in range(L,n,L-1):                   # Karplus-Strong em blocos
        z=min(L-1,n-a); y[a:a+z]=g*.5*(y[a-L:a-L+z]+y[a-L+1:a-L+1+z])
    y=y[:n]*np.minimum(1,np.arange(n)[::-1]/2000)
    return (y+.35*bp(y,180,420))/ (np.abs(y).max()+1e-9)
def dum(d=.5):
    t=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(82*t+38*.035*(1-np.exp(-t/.035))))*np.exp(-t/.13)+.25*lp(rng.normal(size=len(t)),900)*np.exp(-t/.008)
def tek(d=.18,h=1):
    t=np.arange(int(d*SR))/SR; return (bp(rng.normal(size=len(t)),1800*h,5200*h)*np.exp(-t/.022)+.45*np.sin(2*np.pi*930*h*t)*np.exp(-t/.03))
def shk():
    t=np.arange(int(.07*SR))/SR; return hp(rng.normal(size=len(t)),7000)*np.minimum(1,t/.008)*np.exp(-t/.02)
def b808(m,d):
    t=np.arange(int(d*SR))/SR; x=np.sin(2*np.pi*(f(m)*t+20*.03*(1-np.exp(-t/.03)))); return np.tanh(1.7*x)*np.exp(-t/(d*.55))*np.minimum(1,(d-t)/.03)*np.minimum(1,t/.004)
T=[0,4]+[10,16,22,28]                           # inicio de cada cena, em batidas
S=[4*B+6*B*i for i in range(4)]; END=28*B
# INTRO: bordao + oud
def pad(notes,t0,d,g):
    n=int(d*SR); t=np.arange(n)/SR; x=np.zeros((n,2))
    for m in notes:
        for c,dt in((0,-.06),(1,.07)):
            for h in(1,2,3): x[:,c]+=np.sin(2*np.pi*f(m+dt)*h*t+h*m)/h**2
    e=np.minimum(1,t/.5)*np.minimum(1,(d-t)/.5); i=int(t0*SR); m=min(n,N-i); bus['pad'][i:i+m]+=(x*e[:,None])[:m]*g
pad([38,45,50],0,4*B+.4,.05)
for b,m,g in[(.0,50,.9),(1,57,.6),(1.5,58,.5),(2,57,.6),(2.5,55,.5),(3,54,.6),(3.33,51,.55),(3.67,50,.6)]: put('oud',pluck(m,2.2),b*B,.42*g,-.15)
for i,b in enumerate(np.arange(3,4,1/6)): put('perc',tek(h=1.0+.05*i),b*B,.10+.05*i,.2)
# TEMA original, uma frase de 6 batidas por perfume
R=[[(0,62),(.75,63),(1,66),(1.5,67),(2,66),(2.5,63),(3,62),(4,60),(4.5,62),(5,63),(5.5,62)],
   [(0,69),(.5,67),(1,66),(1.75,67),(2,69),(3,70),(3.5,69),(4,67),(4.5,66),(5,63),(5.5,62)],
   [(0,62),(.75,63),(1,66),(1.5,69),(2,70),(2.5,69),(3,67),(3.5,66),(4,67),(4.75,66),(5,63),(5.5,60)],
   [(0,74),(.5,72),(1,70),(1.5,69),(2,70),(2.5,69),(3,67),(3.5,66),(4,63),(4.5,66),(5,63),(5.33,62),(5.67,60)]]
root=[38,38,43,39]
for i,s in enumerate(S):
    for b,m in R[i]: put('oud',pluck(m,1.5,.6),s+b*B,.40 if b%1==0 else .30,-.18)
    for b in(0,3): put('oud',pluck(root[i]+12,2,.3),s+b*B,.30,.25)
    pad([root[i]+12,root[i]+19,root[i]+24],s-.1,6*B+.4,.035)
    for b,d in((0,1.9),(2.5,.8),(3,1.6),(5,.9)): put('bass',b808(root[i]-(12 if root[i]>41 else 0),d*B),s+b*B,.55)
    for b in(0,1.5,3,4.5): put('perc',dum(),s+b*B,1.0 if b==0 else .62)
    for b in(.5,1,2,2.5,3.5,4,5,5.5): put('perc',tek(),s+b*B,.42 if b in(1,2,4,5) else .24,.25)
    for b in(2.75,5.25,5.75): put('perc',tek(h=1.25),s+b*B,.16,-.3)
    for q in range(24): put('perc',shk(),s+q*B/4,.16 if q%2 else .08,.4)
# END CARD: resolve em Re
for b,m in[(0,62),(.5,66),(1,69),(1.5,70),(2,69),(3,66),(3.5,63),(4,62),(5,66),(5.5,63),(6,62)]: put('oud',pluck(m,2,.5),END+b*B,.36,-.18)
pad([38,45,50,54],END,8*B,.05)
for b in(0,1.5,3,4.5,6): put('perc',dum(),END+b*B,1 if b==0 else .5)
for b in(1,2,4,5): put('perc',tek(),END+b*B,.3,.25)
for b in(0,3): put('bass',b808(38,2.6*B),END+b*B,.5)
HIT=END+7*B                                      # golpe final, junto do fade
put('perc',dum(.9),HIT,1.0); put('bass',b808(38,.66),HIT,.55)
for m in(50,57,62): put('oud',pluck(m,.9),HIT,.4)
def rev(x,d,w):
    n=int(d*SR); ir=np.stack([lp(rng.normal(size=n),5000) for _ in'ab'],1)*np.exp(-np.arange(n)/(d*SR/5))[:,None]; ir/=np.sqrt((ir**2).sum(0))
    return x+w*np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)
bus['oud']=rev(bus['oud'],1.8,.35); bus['perc']=rev(bus['perc'],.8,.12)
mus=sum(bus[k] for k in('oud','perc','bass','pad')); mus=np.tanh(mus*1.1)
rms=np.sqrt((mus[int(S[0]*SR):int(END*SR)]**2).mean()); db=lambda x:10**(x/20)
def lev(x,d): return x/np.sqrt((x[np.abs(x)>np.abs(x).max()*.1]**2).mean())*rms*db(d)
def whoosh(d=.7):
    n=int(d*SR); t=np.linspace(0,1,n); x=rng.normal(size=n); return sum(bp(x,a,a*1.8)*np.exp(-((t-c)/.16)**2) for a,c in((400,.35),(900,.45),(2000,.52),(4000,.56)))
def shim(d=.9):
    t=np.arange(int(d*SR))/SR; return sum(np.sin(2*np.pi*h*t+h)*np.exp(-np.maximum(t-o,0)/.25)*(t>o) for h,o in((3520,0),(4435,.08),(5274,.16),(7040,.26),(8870,.36)))*np.minimum(1,t/.02)
def boom(d=1.4):
    t=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(42*t+30*.08*(1-np.exp(-t/.08))))*np.exp(-t/.4)
W=[*S,END]
for w in W: put('sfx',lev(whoosh(),-20),w-.52)
for s in S: put('sfx',lev(shim(),-24),s+2.8)
put('sfx',lev(boom(),-18),END)
fade=np.ones(N); k=int(.4*SR); fade[-k:]=np.linspace(1,0,k)**1.3
def master(x,name):
    x=(x*fade[:,None]); x/=np.abs(x).max(); wavfile.write('/tmp/m.wav',SR,(x*.7).astype(np.float32))
    import re
    for g in[0]:
        o=subprocess.run(['ffmpeg','-hide_banner','-i','/tmp/m.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
        I=float(re.findall(r'I:\s+(-[\d.]+) LUFS',o)[-1])
        t=-13.8-I
        for _ in range(3):
            subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/m.wav','-af',f'volume={t}dB,aresample=192000,alimiter=limit=0.80:level=0:attack=3:release=60,aresample=48000','-ar','48000','-c:a','pcm_s24le',name])
            o=subprocess.run(['ffmpeg','-hide_banner','-i',name,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
            I=float(re.findall(r'I:\s+(-[\d.]+) LUFS',o)[-1]); P=re.findall(r'Peak:\s+(-?[\d.]+)',o)[-1]; t+=-14-I
    print(name,'I',I,'TP',P)
master(mus,'composition/assets/trilha-original-90bpm.wav')
master(mus+bus['sfx'],'composition/assets/mix.wav')
