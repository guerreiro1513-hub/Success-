"""Trilha original (sintetizada do zero): piano de feltro, cordas e contrabaixo. Acordes trocam nos cortes."""
import numpy as np,soundfile as sf,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; D=20.0; n=int(SR*D); L=np.zeros((n+SR*4,2)); W=np.zeros_like(L); rg=np.random.default_rng(4)
hz=lambda m:440*2**((m-69)/12)
def put(b,t,x,p,g):
    i=int(t*SR); x=x[:len(b)-i]; b[i:i+len(x),0]+=x*g*np.cos((p+1)*np.pi/4); b[i:i+len(x),1]+=x*g*np.sin((p+1)*np.pi/4)
def piano(m,v,d=3.4):
    t=np.arange(int(SR*d))/SR; f=hz(m); x=0
    for k in range(1,9): fk=f*k*(1+.00035*k*k)**.5; x=x+np.sin(2*np.pi*fk*t+rg.random()*6)*(v**(.35*k))/k**1.5*np.exp(-t*(.75+.42*k)*(f/260)**.45)
    a=np.minimum(1,t/.007); th=sosfilt(butter(2,900,fs=SR,output='sos'),rg.normal(size=len(t)))*np.exp(-t*70)*.05
    return (x*a+th)*np.minimum(1,(d-t)/.4)*v
def corda(m,d,v):
    t=np.arange(int(SR*d))/SR; x=0
    for q in range(5):
        f=hz(m)*(1+(q-2)*.0016); ph=2*np.pi*f*t+.0045*f/5*np.sin(2*np.pi*(4.7+q*.13)*t+q); x=x+sum(np.sin(k*ph+q*k)/k**1.25*np.exp(-k*f/2600) for k in range(1,12))
    return x/5*np.minimum(1,t/1.1)*np.minimum(1,(d-t)/1.1)*v
C=[(0,3.2,38,(62,65,69,76),(50,57,65)),(3.2,6.2,34,(62,65,70,74),(46,58,65)),(6.2,9.4,41,(60,65,69,76),(53,57,60)),(9.4,12.2,43,(62,65,70,77),(50,58,67)),(12.2,15.4,45,(61,64,67,76),(52,57,61)),(15.4,20.0,38,(62,69,74,78),(50,57,66))]
mel={0:[(1.6,81)],1:[(.0,81),(1.6,77)],2:[(0,79),(1.6,77),(2.4,76)],3:[(0,74),(1.6,82)],4:[(0,81),(1.6,79),(2.4,76)],5:[(0,78),(1.6,81),(2.6,86)]}
for i,(a,b,bass,ar,pad) in enumerate(C):
    e=.5+.5*min(1,(i+1)/4); sq=(0,2,1,3,2,1,3,2,1,0,2)
    for j,t in enumerate(np.arange(a,b-.15,.4)):
        if i==0 and t<.4: continue
        if i==5 and t>18: break
        put(W,t+rg.uniform(0,.012),piano(ar[sq[j%11]],(.34 if j%2 else .42)*e),(-.35,.35)[j%2],.46)
    for t,m in mel[i]: put(W,a+t,piano(m,.62*e,4),.1,.46)
    for k,m in enumerate(pad): put(W,max(0,a-.5),corda(m,b-a+1.4,.5+.5*e),(-.6,0,.6)[k],.085)
    t=np.arange(int(SR*(b-a+.5)))/SR; f=hz(bass); x=(np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)+.18*np.sin(6*np.pi*f*t))*np.minimum(1,t/.03)*np.exp(-t*.55)*np.minimum(1,(t[-1]-t)/.4); put(L,a,x,0,.085*e)
    if i in(1,3,5):
        t=np.arange(int(SR*1.6))/SR; put(L,a,np.sin(2*np.pi*(46*t+14*(1-np.exp(-t*18))/18))*np.exp(-t*3.2),0,.17)
        d=1.3; t=np.arange(int(SR*d))/SR; z=sosfilt(butter(2,[1800,7000],'band',fs=SR,output='sos'),rg.normal(size=len(t)))*(t/d)**3; put(W,a-d,z,0,.035)
t=np.arange(int(SR*2.6))/SR; ir=np.stack([rg.normal(size=len(t))*np.exp(-t*2.5)*np.minimum(1,t/.012) for _ in(0,1)],1); ir=sosfilt(butter(2,[180,5200],'band',fs=SR,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0))
M=W+L+.42*np.stack([fftconvolve(W[:,c],ir[:,c])[:len(W)] for c in(0,1)],1); M=M[:n]; t=np.arange(n)/SR; M*=(np.minimum(1,t/.05)*np.clip((D-t)/1.5,0,1)**1.2)[:,None]
M=np.tanh(M/np.abs(M).max()*1.35); M*=.70/np.abs(M).max(); sf.write(os.path.join(os.path.dirname(os.path.abspath(__file__)),'entrega/trilha-original.wav'),M,SR,subtype='PCM_24')
