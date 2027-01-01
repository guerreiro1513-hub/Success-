"""Trilha original sintetizada (100 BPM, re frigio dominante): batida, sub, pluck, risers e toques nas barras."""
import numpy as np,soundfile as sf,sys
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; DUR=690/30; n=int(SR*DUR); B=.6; rg=np.random.default_rng(9); dr,mu,fx=[np.zeros((n+SR*3,2)) for _ in range(3)]
hz=lambda m:440*2**((m-69)/12); T=lambda d:np.arange(int(SR*d))/SR; F=lambda x,a,b,t='band':sosfilt(butter(2,[a,b] if t=='band' else a,t,fs=SR,output='sos'),x)
def put(b,t,x,p=0,g=1):
    i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    b[i:i+len(x),0]+=x*g*np.cos((p+1)*np.pi/4)*1.2; b[i:i+len(x),1]+=x*g*np.sin((p+1)*np.pi/4)*1.2
def kick(): t=T(.42); return np.tanh(1.8*np.sin(2*np.pi*(48*t+ (150/30)*(1-np.exp(-30*t))))*np.exp(-t*7.5))+F(rg.normal(size=len(t)),3000,None,'high')*np.exp(-t*260)*.12
def clap(): t=T(.28); e=sum(np.exp(-np.clip(t-d,0,9)*(160 if d<.02 else 19))*(t>=d) for d in(0,.011,.022)); return F(rg.normal(size=len(t)),900,5200)*e*.55
def hat(d=.05): t=T(d*3); return F(rg.normal(size=len(t)),7500,None,'high')*np.exp(-t/d*1.6)*.4
def pluck(m,d=1.1): t=T(d); f=hz(m); return sum(np.sin(2*np.pi*f*k*(1+.0004*k*k)*t)/k**1.15*np.exp(-t*(3.2+1.7*k)) for k in range(1,11))*np.minimum(1,t/.002)*.5
def sub(m,d): t=T(d); f=hz(m); return np.tanh(1.6*(np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t)))*np.minimum(1,t/.008)*np.minimum(1,(d-t)/.05)*np.exp(-t*.8)
def pad(m,d): t=T(d); return sum(sum(np.sin(2*np.pi*hz(m)*(1+q*.003)*k*t+q*k)/k**1.5 for k in range(1,7)) for q in(-1,0,1))/3*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.5)
def sopro(d): t=T(d); x=rg.normal(size=len(t)); u=t/d; return (F(x,400,1800)*(1-u)+F(x,2200,9000)*u)*u**2.6
def imp(): t=T(1.5); return np.sin(2*np.pi*(40*t+3*(1-np.exp(-t*20))))*np.exp(-t*3.2)+F(rg.normal(size=len(t)),200,2600)*np.exp(-t*9)*.35
CUT=[0]+[1.8+3.6*i for i in range(6)]
for i in range(3): put(dr,i*B,kick(),0,.75); put(dr,i*B+.3,clap(),.1,.35)
for i in range(6): put(fx,i*.3,pluck(74+(0,1,4,5,7,8)[i],.5),(-.4,.4)[i%2],.34)
put(fx,1.8-.9,sopro(.9),0,.34)
RZ=[38,39,36,38,43,38]; me=[(0,62),(.5,63),(1,66),(1.5,67),(2.25,66),(3,69),(3.5,67),(4,66),(4.75,63),(5.25,62)]
for c in range(6):
    t0=CUT[c+1]; L=3.6 if c<5 else DUR-t0; put(fx,t0,imp(),0,.55)
    if c<5: put(fx,t0+L-.55,sopro(.55),(-.5,.5)[c%2],.36)
    for j in range(int(L/B+.01)):
        t=t0+j*B
        if c==5 and j>3: break
        put(dr,t,kick(),0,.85); 
        if j%2: put(dr,t,clap(),0,.62)
        if j in(2,5): put(dr,t+.45,kick(),0,.5)
        for h in range(4): put(dr,t+h*.15,hat(.10 if h==2 else .035),(.25,-.25)[h%2],(.28,.16,.34,.16)[h])
        put(mu,t,sub(RZ[c]-(12 if RZ[c]>40 else 0),.56),0,.42)
    for b,m in me:
        if b*B<L-.2: put(mu,t0+b*B,pluck(m+(12 if c in(2,4) else 0)),.35*np.sin(b*2),.34); put(mu,t0+b*B+.45,pluck(m+12),-.5*np.sin(b*2),.10)
    for m in(50,57,RZ[c]+24): put(mu,t0,pad(m,L+.3),rg.uniform(-.6,.6),.050)
    if c<5:
        for j in range(5): x=T(.16); q=np.sin(2*np.pi*(hz(86+(0,1,4,5,7)[j])*x))*np.exp(-x*34)+F(rg.normal(size=len(x)),2500,7000)*np.exp(-x*70)*.3; put(fx,t0+(30+4*j)/30,q,.35,.26)
t=T(1.6); ir=np.stack([F(rg.normal(size=len(t)),250,6000)*np.exp(-t*3.6) for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0)); duck=np.ones(len(mu)); 
for s in np.arange(0,DUR,B): i=int(s*SR); k=int(.28*SR); duck[i:i+k]=np.minimum(duck[i:i+k],.45+.55*(np.arange(k)/k)**.8)
W=mu*.9+fx; M=dr+mu*duck[:,None]+fx+.20*np.stack([fftconvolve(W[:,c],ir[:,c])[:len(W)] for c in(0,1)],1); M=M[:n]; t=np.arange(n)/SR; M*=np.clip((DUR-t)/.9,0,1)[:,None]; M=np.tanh(M/np.abs(M).max()*1.9); M*=.78/np.abs(M).max(); sf.write(sys.argv[1],M,SR,subtype='PCM_24')
