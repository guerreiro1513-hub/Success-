"""Efeitos sonoros sintetizados (sem amostras de terceiros): sopro nas trocas, estalo nas legendas, batida no 3D."""
import numpy as np,subprocess
SR=48000
def sopro(d,pico,f0,f1,semente,lado=1):
    """Ruído filtrado que sobe de f0 a f1 até `pico` (s) e desce; passa de um lado para o outro."""
    n=int(d*SR); r=np.random.default_rng(semente); J=1024; P=J//4; w=np.hanning(J); o=np.zeros((n+J,2)); fr=np.fft.rfftfreq(J,1/SR)+1
    for i in range(0,n,P):
        t=i/SR; s=t/pico if t<pico else 1-(t-pico)/(d-pico); s=max(s,0); fc=f0*(f1/f0)**s
        e=np.exp(-.5*(np.log2(fr/fc)/.75)**2)*(s**2.2); pan=lado*.55*np.tanh((t-pico)*9)
        for c,g in ((0,np.sqrt((1-pan)/2)),(1,np.sqrt((1+pan)/2))):
            o[i:i+J,c]+=np.fft.irfft(np.fft.rfft(r.normal(size=J)*w)*e)*w*g
    return o[:n]/np.abs(o).max()
def estalo(tom=1.0):
    t=np.arange(int(.11*SR))/SR; f=tom*(420+900*np.exp(-t*70)); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*48)*np.clip(t/.0015,0,1)
    return np.repeat((x/np.abs(x).max())[:,None],2,1)
def batida(d=.9):
    t=np.arange(int(d*SR))/SR; x=np.sin(2*np.pi*np.cumsum(52+70*np.exp(-t*28))/SR)*np.exp(-t*5.5)
    x+=.25*np.sin(2*np.pi*np.cumsum(104+140*np.exp(-t*28))/SR)*np.exp(-t*9); x*=np.clip(t/.003,0,1)*np.clip((d-t)/.1,0,1)
    return np.repeat((x/np.abs(x).max())[:,None],2,1)
# tipo -> (som, instante do pico dentro do som, volume do pico em dB)
def _tipo(k,i):
    L=1 if i%2 else -1
    return {"forte":lambda:(sopro(.62,.36,260,3600,i,L),.36,-5.5),"leve":lambda:(sopro(.34,.17,500,3000,i,L),.17,-11.5),
            "porta":lambda:(sopro(.95,.62,180,4200,i,L),.62,-5.5),"estalo":lambda:(estalo([1,1.12,.92][i%3]),.004,-15.5),
            "batida":lambda:(batida(),.02,-13)}[k]()
def gera(saida,dur,marcas):
    """marcas = [(segundo do pico, tipo)]"""
    o=np.zeros((int(dur*SR)+SR,2))
    for i,(t,k) in enumerate(sorted(marcas)):
        x,p,db=_tipo(k,i); a=int((t-p)*SR); c=max(0,-a); a=max(a,0); o[a:a+len(x)-c]+=x[c:]*10**(db/20)
    o=o[:int(dur*SR)].astype(np.float32)
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_f32le",saida],input=o.tobytes(),check=True)
