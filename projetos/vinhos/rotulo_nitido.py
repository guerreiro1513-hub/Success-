"""Aplica a foto do rotulo em cada quadro pela posicao 3D exata do pixel (sem interpolar letra): a luz vem do render, a impressao vem da foto."""
import os,json,numpy as np,cv2
D=os.path.dirname(os.path.abspath(__file__))
LOC={'p2':[('catena',0,0)],'p3':[('catena',0,0)],'p4':[('zapata',0,0)],'p5':[('zapata',0,0)],'p6':[('catena',-.62,.25),('zapata',.62,.25)]}
NOVO={'catena':'catena_hd','zapata':'zapata_cabernet_hd'}; VELHO={'catena':'catena_hd','zapata':'zapata_hd'}
def tinta(n):
    """separa papel (luz da foto) de impressao: devolve impressao/papel e a cor media do papel"""
    a=cv2.imread(f'{D}/rotulo_{n}.png')[...,::-1].astype(np.float32); h,w=a.shape[:2]; p=cv2.resize(a,(w//8,h//8),interpolation=cv2.INTER_AREA); k=int(w/8*.11)|1
    p=np.dstack([cv2.morphologyEx(p[...,i],cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))) for i in range(3)]); p=cv2.GaussianBlur(p,(0,0),k*.6); p=cv2.resize(p,(w,h),interpolation=cv2.INTER_CUBIC); return np.clip(a/p,0,1.12),np.median(p.reshape(-1,3),0)
_c={}
def tx(n):
    if n not in _c: _c[n]=tinta(n)
    return _c[n]
def amostra(t,u,v,m):
    """le a foto no tamanho em que aparece na tela, sem serrilhar: filtro na medida, horizontal separado (o rotulo vira de lado na borda)"""
    h,w=t.shape[:2]; X=(u*w-.5).astype(np.float32); Y=(v*h-.5).astype(np.float32); gx=np.abs(np.gradient(X,axis=1)); gy=np.abs(np.gradient(Y,axis=0)); c=cv2.erode(m.astype(np.uint8),np.ones((3,3)))>0
    if c.sum()<50: return None
    sy=.40*float(np.median(gy[c])); sx=.40*float(np.percentile(gx[c],10)); N=[cv2.GaussianBlur(t,(0,0),sigmaX=max(.3,sx*q),sigmaY=max(.3,sy)) for q in(1,2,4)]; L=np.clip(np.log2(np.maximum(np.where(c,gx,0),1e-3)*.40/max(sx,1e-3)),0,2); L=np.where(c,L,2)
    R=[cv2.remap(n,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE) for n in N]; f=L[...,None]; return np.where(f<1,R[0]*(1-f)+R[1]*f,R[1]*(2-f)+R[2]*(f-1)).astype(np.float32)
def mascara(P,p):
    m=np.zeros(P.shape[:2],bool)
    for b,cx,cy in LOC.get(p,()):
        g=json.load(open(f'{D}/geo_{b}.json')); x,y,z=P[...,0]-cx,P[...,1]-cy,P[...,2]; r=np.hypot(x,y); m|=(np.abs(r-g['R'])<.0028)&(y<0)&(z>g['z0']-.001)&(z<g['z1']+.001)&(x/r>max(g['A'],-.985)-.004)&(x/r<min(g['B'],.985)+.004)
    return m
def aplica(img,P,p):
    for b,cx,cy in LOC.get(p,()):
        g=json.load(open(f'{D}/geo_{b}.json')); x,y,z=P[...,0]-cx,P[...,1]-cy,P[...,2]; r=np.hypot(x,y); m=(np.abs(r-g['R'])<.0028)&(y<0)&(z>g['z0']-.001)&(z<g['z1']+.001)&(x/r>max(g['A'],-.985)-.004)&(x/r<min(g['B'],.985)+.004)
        if m.sum()<200: continue
        yy,xx=np.where(m); M=40; y0,y1,x0,x1=max(0,yy.min()-M),yy.max()+M,max(0,xx.min()-M),xx.max()+M; s=(slice(y0,y1),slice(x0,x1)); m=m[s]; u=((x/r)[s]-g['A'])/(g['B']-g['A']); v=(g['z1']-z[s])/(g['z1']-g['z0']); u=np.where(m,u,0); v=np.where(m,v,0)
        (tn,cn),(tv,cv_)=tx(NOVO[b]),tx(VELHO[b]); new=amostra(tn,u,v,m)
        if new is None: continue
        old=cv2.remap(cv2.GaussianBlur(tv,(0,0),2),(u*tv.shape[1]).astype(np.float32),(v*tv.shape[0]).astype(np.float32),cv2.INTER_LINEAR); I=img[s]; w=cv2.erode((m&(old.min(2)>.955)).astype(np.uint8),np.ones((3,3))).astype(np.float32); w[cv2.erode(m.astype(np.uint8),np.ones((5,5)))==0]=0
        larg=x1-x0-2*M; sx=max(3,larg*.018); sy=larg*.16   # num cilindro a luz muda na horizontal: borra bem mais na vertical
        def bl(t): t=cv2.copyMakeBorder(t,int(sy*2),int(sy*2),0,0,cv2.BORDER_CONSTANT,value=0); t=cv2.GaussianBlur(t,(0,0),sigmaX=sx,sigmaY=sy)+.01*cv2.GaussianBlur(t,(0,0),sigmaX=sx*4,sigmaY=sy); return t[int(sy*2):-int(sy*2)]
        luz=bl(I*w[...,None])/(bl(w)[...,None]+1e-6)
        tom=(cn/cn.max())/(cv_/cv_.max()); o=luz*tom**.7*np.clip(new,0,1.2)**1.08; a=np.where(m,np.clip(cv2.blur(m.astype(np.float32),(3,3))*1.5-.5,.35,1),0)[...,None]; img[s]=I*(1-a)+np.clip(o,0,255)*a
        J=img[s]; e=cv2.dilate(m.astype(np.uint8),np.ones((3,3)))-cv2.erode(m.astype(np.uint8),np.ones((3,3))); e=cv2.blur(e.astype(np.float32),(3,3))[...,None]; img[s]=J*(1-e)+cv2.GaussianBlur(J,(0,0),.9)*e   # borda sem degrau
    return img
