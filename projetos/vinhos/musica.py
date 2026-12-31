"""Musica do video escolhido pelo Emilio. A faixa e' um loop exato de 9,6 s tocado 3 vezes: a mediana das 3 voltas tira lata/liquido (que nao se repetem).
uso: musica.py <audio.wav 48k> <saida.wav>"""
import sys,numpy as np,soundfile as sf
from scipy.signal import stft,istft
CORTES=(2.0,4.4,6.8,9.2,11.6); DUR=15.2
y,sr=sf.read(sys.argv[1]); n=int(round(9.6*sr)); v=y[:3*n].reshape(3,n,2)
# ajuste fino de atraso entre as voltas
def alinha(b,a):
    k=np.arange(-40,41); c=[float((np.roll(b,s,0).mean(1)*a.mean(1)).sum()) for s in k]; return np.roll(b,k[int(np.argmax(c))],0),k[int(np.argmax(c))]
R=[v[0]]
for i in(1,2): b,s=alinha(v[i],v[0]); R.append(b); print('volta',i,'atraso',s)
Z=np.array([[stft(np.tile(r[:,c],3),sr,nperseg=2048,noverlap=1536)[2] for c in(0,1)] for r in R]); M=np.median(Z.real,0)+1j*np.median(Z.imag,0)
L=np.stack([istft(M[c],sr,nperseg=2048,noverlap=1536)[1][n:2*n] for c in(0,1)],1)
for i in range(3): d=R[i]-L; e=np.sqrt((d**2).mean(1)); print('ruido tirado da volta',i,[round(float(20*np.log10(np.sqrt((e[j*n//10:(j+1)*n//10]**2).mean())+1e-9))) for j in range(10)])
print('loop limpo dB',round(float(20*np.log10(L.std())),1),'emenda',np.abs(L[0]-L[-1]).max().round(4))
# escolhe onde comecar: batidas fortes nos cortes (batida cai em .58 + .6 i)
f,t,P=stft(np.tile(L.mean(1),3),sr,nperseg=2048,noverlap=2048-480); q=np.log1p(300*np.abs(P[(f<6000)&(f>20)])); o=np.maximum(0,np.diff(q,axis=1)).sum(0); T=lambda s:o[int((s+9.6)*100)-3:int((s+9.6)*100)+4].max()
nota=lambda i:sum(T((.58+.6*i-.2+c)%9.6) for c in CORTES)+.8*T((.58+.6*i-.2+11.6)%9.6); i=max(range(16),key=nota); print('comeca na batida',i,[round(float(T((.58+.6*i-.2+c)%9.6)),1) for c in(.2,)+CORTES],'media',round(float(np.mean([T(.58+.6*j) for j in range(15)])),1))
a=int(round((.58+.6*i-.2)*sr)); s=np.tile(L,(5,1))[n+a:n+a+int(DUR*sr)].copy(); x=int(.02*sr); s[:x]*=np.linspace(0,1,x)[:,None]; k=int(1.5*sr); s[-k:]*=np.cos(np.linspace(0,np.pi/2,k))[:,None]
s*=10**(-3/20)/np.abs(s).max(); sf.write(sys.argv[2],s,sr,subtype='PCM_16')
