"""Musica escolhida pelo Emilio (audio do video 1), so' cortada: sem a vinheta do TikTok, com uma emenda na batida para cobrir a tela final."""
import sys,numpy as np,soundfile as sf
y,sr=sf.read(sys.argv[1]); B=60/117.05; c=10.6+21*B; b=c-16*B; x=int(.03*sr); DUR=24
i,j=int(c*sr),int(b*sr); w=np.linspace(0,1,x)[:,None]; need=int(DUR*sr)-i
o=np.vstack([y[:i],y[j:j+need]]); o[i-x:i]=y[i-x:i]*np.cos(w*np.pi/2)+y[j-x:j]*np.sin(w*np.pi/2)
f=int(1.3*sr); o[-f:]*=np.cos(np.linspace(0,np.pi/2,f))[:,None]; o*=10**(-1/20)
sf.write(sys.argv[2],o,sr,subtype='PCM_16'); print('emenda em',round(c,2),'volta para',round(b,2),'dur',len(o)/sr)
