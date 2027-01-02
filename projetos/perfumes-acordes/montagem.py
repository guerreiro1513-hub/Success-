"""Monta os quadros finais. uso: montagem.py <pasta render> <saida> <lista de quadros>"""
import cv2,numpy as np,sys,os,functools; from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__)); FT=D+'/../vinhos/fontes/'; W,H=1500,2080; w,h=1080,1920
NR=66; GAN=54; BL=108; FIM=96; N=GAN+5*BL+FIM     # 100 BPM = 18 quadros por batida
V,E,C=(255,255,255),(24,20,18),(250,240,225)
P=dict(  # acordes em ordem de destaque (fontes no LEIAME)
 amber=('AL HARAMAIN','Amber Oud','Carbon Edition',[('aquático',(38,150,190)),('fresco',(140,205,225)),('cítrico',(244,232,72)),('fougère',(58,120,84)),('verde',(96,190,70))],(150,215,255)),
 dreams=('MEGA COLLECTION','True Dreams','',[('cítrico',(244,232,72)),('amadeirado',(128,76,38)),('especiado',(206,68,34)),('terroso',(92,70,54)),('balsâmico',(176,134,92))],(255,190,110)),
 givenchy=('GIVENCHY','Gentleman','',[('especiado',(206,68,34)),('couro',(96,48,30)),('amadeirado',(146,90,46)),('terroso',(92,74,58)),('animálico',(168,110,72))],(255,200,130)),
 ottoman=('MAISON ALHAMBRA','Chateau Ottoman','',[('amadeirado',(128,76,38)),('cítrico',(244,232,72)),('frutado',(236,92,52)),('especiado',(190,62,32)),('almiscarado',(222,210,236))],(255,220,160)),
 perseus=('MAISON ALHAMBRA','Perseus Exclusif','',[('amadeirado',(128,76,38)),('amendoado',(206,160,112)),('baunilha',(252,236,168)),('âmbar',(226,120,40)),('especiado',(190,62,32))],(205,190,255)))
K=list(P); TOPO=dict(amber=575,dreams=560,givenchy=590,ottoman=595,perseus=425); LARG=[396,372,348,324,300]; BX,BY,BH=1008,930,78     # barras no espaco do fundo fixo
fonte=functools.lru_cache(None)(lambda n,t:ImageFont.truetype(FT+n,t))
import glob; acha=lambda *k:os.path.basename([f for f in sorted(glob.glob(FT+'*')) if all(x in f.lower() for x in k)][0])
MS,MB,CG=acha('montserrat','500'),acha('montserrat','700'),acha('cormorant','600','normal')
sv=lambda u:(lambda t:t*t*(3-2*t))(np.clip(u,0,1)); eo=lambda u:1-(1-np.clip(u,0,1))**3
def volta(u): u=np.clip(u,0,1)-1; return 1+2.2*u**3+1.2*u**2
def le(n): return cv2.imread(n+('.png' if os.path.exists(n+'.png') else '.webp'))   # render novo (png) ou guardado (webp)
@functools.lru_cache(8)
def placa(R,k): return le(f'{R}/{k}/placa').astype(np.float32)
@functools.lru_cache(12)
def frasco(R,k,i):
    """fundo fixo + area do frasco no quadro i, com borda suave"""
    i=min(i,NR-1); b=placa(R,k).copy(); n=f'{R}/{k}/{i:03d}'; a=le(n)
    x0,y0,x1,y1=map(int,open(n+'.txt').read().split()); 
    if a.shape[1]!=x1-x0: a=cv2.resize(a,(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC); g=cv2.GaussianBlur(a,(0,0),1.2); a=cv2.addWeighted(a,1.35,g,-.35,0)
    hh,ww=y1-y0,x1-x0; m=np.minimum(np.minimum(np.arange(ww),np.arange(ww)[::-1])[None]/16.,np.minimum(np.arange(hh)/10.,np.arange(hh)[::-1]/44.)[:,None]); m=sv(m)[...,None]; b[y0:y1,x0:x1]=a.astype(np.float32)*m+b[y0:y1,x0:x1]*(1-m); return b
def sobre(img,rgba,x,y,a=1.):
    q=np.asarray(rgba,np.float32); X0,Y0=max(0,x),max(0,y); X1,Y1=min(img.shape[1],x+q.shape[1]),min(img.shape[0],y+q.shape[0])
    if X1<=X0 or Y1<=Y0 or a<=0: return
    q=q[Y0-y:Y1-y,X0-x:X1-x]; al=q[...,3:]/255*a; img[Y0:Y1,X0:X1]=img[Y0:Y1,X0:X1]*(1-al)+q[...,2::-1]*al
@functools.lru_cache(None)
def texto(t,f,tam,cor,esp=0,sombra=14):
    F=fonte(f,tam); wd=[F.getlength(c)+esp for c in t] if esp else None; L=int((sum(wd)-esp if esp else F.getlength(t))+2); pd=40; A,B=F.getmetrics(); im=Image.new('L',(L+2*pd,A+B+2*pd)); d=ImageDraw.Draw(im)
    if esp:
        x=pd
        for c,q in zip(t,wd): d.text((x,pd),c,255,font=F); x+=q
    else: d.text((pd,pd),t,255,font=F)
    m=np.asarray(im,np.float32); o=np.zeros(m.shape+(4,),np.float32); s=np.clip(cv2.GaussianBlur(m,(0,0),sombra)*1.5,0,255)*.62 if sombra else m*0; al=m+s*(1-m/255); o[...,:3]=np.array(cor,np.float32)*(m/np.maximum(al,1))[...,None]; o[...,3]=al; return o
def barra(img,k,j,f):
    """barra liquida: cresce, passa um pouco, volta e respira"""
    t,c=P[k][3][j]; u=(f-30-4*j)/15
    if u<=0: return
    L=LARG[j]*volta(u)+(3.2*np.sin(f*.13+j*1.1) if u>1 else 0); L=max(6,L); S=3; n=int(LARG[j]*1.2)+20; im=Image.new('L',(n*S,BH*S)); d=ImageDraw.Draw(im); r=20*S
    d.rounded_rectangle((-60,1.5*S,L*S,(BH-1.5)*S),r,fill=255); a=np.asarray(im.resize((n,BH),Image.LANCZOS),np.float32); yy=np.linspace(0,1,BH)[:,None,None]; xx=np.arange(n)[None,:,None]
    base=np.array(c,np.float32)[None,None]*(1.10-.22*yy)+np.exp(-((yy-.10)/.07)**2)*34; br=(f-30-4*j-16)*17.-60; base=base+np.exp(-((xx-br+yy*40)/26)**2)*70
    if u<1.3: base=base+np.exp(-((xx-L)/16)**2)*90*np.clip(1.3-u,0,1)
    q=np.concatenate([np.clip(np.broadcast_to(base,(BH,n,3)),0,255),a[...,None]*.96],2); y=BY+j*(BH+5); sh=np.zeros((BH+60,n+60,4),np.float32); sh[30:30+BH,30:30+n,3]=a*.5; sh[...,3]=cv2.GaussianBlur(sh[...,3],(0,0),13); sobre(img,sh,BX-30,y-20); sobre(img,q,BX,y)
    lum=np.dot(c,(.3,.59,.11)); g=texto(t,MB,35,E if lum>135 else V,0,0); v=eo((f-36-4*j)/10); hh,ww=g.shape[:2]; X=BX+34-40+int((1-v)*-26); sobre(img,g,X,y+BH//2-hh//2-1,float(v))
def janela(img,cx,cy,z): M=np.float32([[z,0,w/2-cx*z],[0,z,h/2-cy*z]]); return cv2.warpAffine(img,M,(w,h),flags=cv2.INTER_CUBIC if abs(z-1)>1e-4 or cx%1 or cy%1 else cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
def po(img,k,f,q=46):
    g=np.random.default_rng(K.index(k)+3); cor=np.array(P[k][4][::-1],np.float32); Z=np.zeros((h//2,w//2),np.float32)
    for x,y,r,s,ph in g.random((q,5)):
        X=(x*1.1*w+18*np.sin(f*.03+ph*6))%w/2; Y=(y*h-f*(.5+1.6*s))%h/2; cv2.circle(Z,(int(X*16),int(Y*16)),int((1+4.5*r**4)*16),float((.10+.34*s*r)*(.55+.45*np.sin(f*.11+ph*20))),-1,cv2.LINE_AA,4)
    img+=cv2.resize(cv2.GaussianBlur(Z,(0,0),1.3),(w,h))[...,None]*cor
def lado(img,s): return cv2.blur(img,(max(1,int(s)),1)) if s>1 else img
def cena(R,k,f):
    im=frasco(R,k,f); 
    if f>=30: im=im.copy(); [barra(im,k,j,f) for j in range(5)]
    p=sv((f-14)/32); z=1.13-.13*sv(f/46)+.035*sv((f-50)/70); cx=750+(960-750)*p; cy=TOPO[k]+490/z
    lim=w/2/z; cx=min(cx,W-lim); cy=np.clip(cy,h/2/z,H-h/2/z); o=janela(im,float(cx),float(cy),float(z)); yy=np.linspace(0,1,h)[:,None,None]; o*=1-dict(ottoman=.64,perseus=.66,dreams=.56).get(k,.42)*np.clip(1-yy/.26,0,1)**1.3; po(o,k,f)
    m,n,s=P[k][:3]; a=eo((f-5)/12); g=texto(m,MS,31,C,9); sobre(o,g,w//2-g.shape[1]//2,176-40+int(14*(1-a)),float(a)); a=eo((f-8)/14); g=texto(n,CG,122,V); sobre(o,g,w//2-g.shape[1]//2,210-40+int(26*(1-a)),float(a))
    if s: a=eo((f-12)/14); g=texto(s,MS,36,C,3); sobre(o,g,w//2-g.shape[1]//2,352-40+int(14*(1-a)),float(a))
    return o
def quadro(R,x):
    if x<GAN:   # gancho: um frasco por meia batida, girando rapido
        j,r=divmod(x,9); k=K[min(j,4)]; 
        if j>=5: r+=9*(j-5); j=4
        r=x-9*j; im=frasco(R,k,min(6+r*2,40)); z=1.20-.008*r; cy=max(TOPO[k]+390/z,h/2/z); o=janela(im,750.,float(cy),z); o=lado(o,70*max(0,1-r/3)); o*=.86; po(o,k,x)
        for i,t in enumerate(('Que cheiro','tem cada um?')): a=eo((x+6-i*4)/8); g=texto(t,CG,148,V,0,20); sobre(o,g,w//2-g.shape[1]//2,232+i*132-40,float(a))
        return o
    x-=GAN
    if x<5*BL:
        j,f=divmod(x,BL); o=cena(R,K[j],f); s=max(0,1-f/5)*(150 if j else 90)+max(0,(f-(BL-4))/4)*150; return lado(o,s)
    f=x-5*BL; o=fundo_fim(R).copy()   # fecho: os cinco inteiros, em cartoes (3 em cima, 2 embaixo)
    for j,k in enumerate(K):
        lw,x0=(336,24+j*348) if j<3 else (510,24+(j-3)*522); y0=(520,1152)[j>2]; hh=616; u=eo((f+6-4*j)/16)
        if f+6<=4*j: continue
        z=((.475 if k=='perseus' else .56)+.02*sv(f/FIM))*(1.12-.12*u); im=frasco(R,k,NR-1); c=cv2.warpAffine(im,np.float32([[z,0,lw/2-750*z],[0,z,hh/2-MEIO[k]*z]]),(lw,hh),flags=cv2.INTER_AREA)
        q=np.concatenate([c[...,::-1],cartao(lw,hh)],2); y=y0+int((1-u)*260); s=np.zeros((hh+80,lw+80,4),np.float32); s[40:-40,40:-40,3]=cartao(lw,hh)[...,0]*.6; s[...,3]=cv2.GaussianBlur(s[...,3],(0,0),16); sobre(o,s,x0-40,y-28,float(u)); sobre(o,q,x0,y,float(min(1,u*1.6)))
    po(o,K[-1],x); a=eo((f-10)/14); g=texto('Qual você usaria?',CG,136,V,0,20); sobre(o,g,w//2-g.shape[1]//2,212-40+int(24*(1-a)),float(a)); a=eo((f-24)/14); g=texto('comenta aqui',MS,42,C,5); sobre(o,g,w//2-g.shape[1]//2,392-40,float(a)); return lado(o,max(0,1-f/5)*150)
MEIO=dict(amber=1040,dreams=1030,givenchy=1040,ottoman=1040,perseus=965)
@functools.lru_cache(None)
def fundo_fim(R): b=cv2.GaussianBlur(placa(R,K[-1]),(0,0),38); return janela(b,750.,1040.,1.)*.42
@functools.lru_cache(None)
def cartao(a,b):
    im=Image.new('L',(a*3,b*3)); ImageDraw.Draw(im).rounded_rectangle((0,0,a*3-1,b*3-1),84,fill=255); return np.asarray(im.resize((a,b),Image.LANCZOS),np.float32)[...,None]
if __name__=='__main__':
    R,S,l=sys.argv[1:4]; os.makedirs(S,exist_ok=True); cv2.setNumThreads(1)
    for x in map(int,l.split(',')): o=quadro(R,x); o=o+np.random.default_rng(x).normal(0,1.1,(h,w,1)); cv2.imwrite(f'{S}/{x:04d}.png',np.clip(o,0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
