"""Efeitos sonoros sintetizados (sem amostras de terceiros): um sopro discreto em cada transição."""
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
# tipo -> (som, instante do pico dentro do som, volume do pico em dB)
def _tipo(k,i):
    L=1 if i%2 else -1
    return {"troca":lambda:(sopro(.62,.36,220,2200,i,L),.36,-16),"porta":lambda:(sopro(.95,.62,180,2600,i,L),.62,-15.5)}[k]()
def gera(saida,dur,marcas):
    """marcas = [(segundo do pico, tipo)]"""
    o=np.zeros((int(dur*SR)+SR,2))
    for i,(t,k) in enumerate(sorted(marcas)):
        x,p,db=_tipo(k,i); a=int((t-p)*SR); c=max(0,-a); a=max(a,0); o[a:a+len(x)-c]+=x[c:]*10**(db/20)
    o=o[:int(dur*SR)].astype(np.float32)
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_f32le",saida],input=o.tobytes(),check=True)
