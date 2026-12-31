"""Rotulos em alta: Catena = foto maior do mesmo rotulo, alinhada a anterior; Zapata = foto original com
limpeza de compressao e afiacao de contornos (filtro de choque coerente). Nada e' redesenhado."""
import cv2,numpy as np,os
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))
def rgb(p,bg=None):
    im=Image.open(p).convert('RGBA'); b=Image.new('RGBA',im.size,(12,10,9,255)); b.alpha_composite(im); return np.array(b.convert('RGB'))
def choque(L,it,s1=1.5,s2=4,bl=.6):
    """realca contorno ao longo da direcao local: letra fica lisa e nitida, sem mudar de forma"""
    L=L.astype(np.float32); h,w=L.shape
    for _ in range(it):
        g=cv2.GaussianBlur(L,(0,0),1); e=cv2.cornerEigenValsAndVecs(cv2.GaussianBlur(g,(0,0),s2*.5),int(s2*2+1),3).reshape(h,w,3,2); x,y=e[:,:,1,0],e[:,:,1,1]
        gg=cv2.GaussianBlur(L,(0,0),s1); xx=cv2.Sobel(gg,cv2.CV_32F,2,0,ksize=5); xy=cv2.Sobel(gg,cv2.CV_32F,1,1,ksize=5); yy=cv2.Sobel(gg,cv2.CV_32F,0,2,ksize=5); v=x*x*xx+2*x*y*xy+y*y*yy
        er=cv2.erode(L,np.ones((3,3))); di=cv2.dilate(L,np.ones((3,3))); t=1/(1+np.exp(np.clip(v*.02,-30,30))); alvo=er*(1-t)+di*t; L=L*(1-bl)+alvo*bl
    return L
def catena(K=6):
    old=rgb(D+'/source/catena.png')[393:720,29:225]; H,W=old.shape[:2]; ref=cv2.resize(old,(W*2,H*2),interpolation=cv2.INTER_CUBIC); new=rgb(D+'/source/catena_rotulo.png')
    g=lambda a:cv2.GaussianBlur(cv2.cvtColor(a,cv2.COLOR_RGB2GRAY),(0,0),1.2).astype(np.float32)
    sx,sy=369/(W*2),606/(H*2); M=np.array([[sx,0,57],[0,sy,16],[0,0,1]],np.float32); cc,M=cv2.findTransformECC(g(ref),g(new),M,cv2.MOTION_HOMOGRAPHY,(3,400,1e-7),None,5); print('alinhamento Catena',round(cc,4))
    T=M@np.diag([2/K,2/K,1]).astype(np.float32)@np.array([[1,0,.0],[0,1,.0],[0,0,1]],np.float32); big=cv2.warpPerspective(new,T,(W*K,H*K),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    lab=cv2.cvtColor(big,cv2.COLOR_RGB2LAB); L=lab[...,0].astype(np.float32); C=choque(L,3,1.2,3,.45); lab[...,0]=np.clip(.45*L+.55*C,0,255); return cv2.cvtColor(lab,cv2.COLOR_LAB2RGB),old
def zapata(K=4):
    """close do rotulo Malbec Alta: recorta, endireita a curva de cima/baixo coluna a coluna e iguala a exposicao"""
    old=rgb(D+'/source/zapata.png')[316:455,5:180]; a=rgb(D+'/source/zapata_rotulo.png'); l=cv2.GaussianBlur(a.max(2),(0,0),1)
    ln=np.where(l[310]>110)[0]; x0,x1=ln[0]+1,ln[-1]-1; X=np.arange(x0,x1+1); top=[];bot=[]
    g=cv2.GaussianBlur(a.min(2).astype(np.float32),(0,0),.8)  # canal minimo: separa papel de vidro azulado
    for x in X:
        d=np.diff(g[:,x]); top.append(158+int(np.argmax(d[158:184]))+1); bot.append(436+int(np.argmin(d[436:462])))
    ok=(X>x0+12)&(X<x1-12); print('topo',top[::45],'base',bot[::45]); pt=np.polyfit(X[ok],np.array(top)[ok],2); pb=np.polyfit(X[ok],np.array(bot)[ok],2); H=int(round(np.median(np.array(bot)[ok]-np.array(top)[ok]))); W=x1-x0; print('zapata rotulo',W,H,round(H/W,3))
    u=x0+(np.arange(W*K)+.5)/K; v=(np.arange(H*K)+.5)/(H*K); t=np.polyval(pt,u)+1.5; b=np.polyval(pb,u)-1.5; mx=np.tile(u,(H*K,1)).astype(np.float32); my=(t[None]+(b-t)[None]*v[:,None]).astype(np.float32)
    lab=cv2.cvtColor(a,cv2.COLOR_RGB2LAB); lab[...,0]=cv2.fastNlMeansDenoising(lab[...,0],None,3,3,9); 
    for q in(1,2): lab[...,q]=cv2.fastNlMeansDenoising(lab[...,q],None,5,3,9)
    big=cv2.remap(lab,mx,my,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE); L=big[...,0].astype(np.float32); L=cv2.GaussianBlur(L,(0,0),1.5); L=L+.9*(L-cv2.GaussianBlur(L,(0,0),5))
    alvo=np.percentile(cv2.cvtColor(old,cv2.COLOR_RGB2LAB)[...,0],60); L=L*alvo/np.percentile(L,60); big[...,0]=np.clip(L,0,255); return cv2.cvtColor(big,cv2.COLOR_LAB2RGB),old
def zapata_foto(K=8):
    """versao CATENA ZAPATA: foto 1000 px enviada; so' limpeza de compressao, endireitar a curva e ampliar"""
    a=rgb(D+'/source/zapata_orig.png')[458:610,405:595]; l=cv2.GaussianBlur(a.min(2).astype(np.float32),(0,0),.7); h,w=l.shape
    ln=np.where(l[h//2]>90)[0]; print('largura',ln[0],ln[-1],w)
    x0,x1=ln[0]+1,ln[-1]-1; X=np.arange(x0,x1+1); d=np.diff(l,axis=0); top=np.array([np.argmax(d[:22,x])+1 for x in X]); bot=np.array([h-24+np.argmin(d[h-24:,x]) for x in X]); print(top[::20],bot[::20])
    ok=(X>x0+8)&(X<x1-8); aj=lambda t:np.polyfit(X[ok],t[ok],2); pt,pb=aj(top),aj(bot); H=int(round(np.median((bot-top)[ok]))); W=x1-x0
    u=x0+(np.arange(W*K)+.5)/K; v=(np.arange(H*K)+.5)/(H*K); t=np.polyval(pt,u)+1; b=np.polyval(pb,u)-1; mx=np.tile(u,(H*K,1)).astype(np.float32); my=(t[None]+(b-t)[None]*v[:,None]).astype(np.float32)
    lab=cv2.cvtColor(a,cv2.COLOR_RGB2LAB); lab[...,0]=cv2.fastNlMeansDenoising(lab[...,0],None,3,3,9)
    for q in(1,2): lab[...,q]=cv2.fastNlMeansDenoising(lab[...,q],None,5,3,9)
    big=cv2.remap(lab,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); L=cv2.GaussianBlur(big[...,0].astype(np.float32),(0,0),3); L=L+1.0*(L-cv2.GaussianBlur(L,(0,0),10)); big[...,0]=np.clip(L,0,255); return cv2.cvtColor(big,cv2.COLOR_LAB2RGB),a
def zapata_cabernet(K=4):
    """close do rotulo Cabernet Sauvignon Alta (o vinho da pagina enviada): recorta, endireita a curva e amplia; nada e' redesenhado"""
    a=rgb(D+'/source/zapata_cabernet.png'); g=cv2.GaussianBlur(a.max(2).astype(np.float32),(0,0),.8); ln=np.where(g[330]>90)[0]; x0,x1=ln[0]+1,ln[-1]-1; X=np.arange(x0,x1+1); d=np.diff(g,axis=0)
    top=np.array([176+np.argmax(d[176:202,x])+1 for x in X]); bot=np.array([462+np.argmin(d[462:490,x]) for x in X]); print('topo',top[::45],'base',bot[::45])
    def aj(t):
        ok=(X>x0+6)&(X<x1-6)
        for _ in range(4): f=np.polyfit(X[ok],t[ok],2); ok&=np.abs(np.polyval(f,X)-t)<1.6
        return f
    pt,pb=aj(top),aj(bot); W=x1-x0; H=int(round(np.median(np.polyval(pb,X)-np.polyval(pt,X)))); u=x0+(np.arange(W*K)+.5)/K; v=(np.arange(H*K)+.5)/(H*K); t=np.polyval(pt,u)+1.5; b=np.polyval(pb,u)-2.5; mx=np.tile(u,(H*K,1)).astype(np.float32); my=(t[None]+(b-t)[None]*v[:,None]).astype(np.float32)
    lab=cv2.cvtColor(a,cv2.COLOR_RGB2LAB); lab[...,0]=cv2.fastNlMeansDenoising(lab[...,0],None,3,3,9)
    for q in(1,2): lab[...,q]=cv2.fastNlMeansDenoising(lab[...,q],None,5,3,9)
    big=cv2.remap(lab,mx,my,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE); L=cv2.GaussianBlur(big[...,0].astype(np.float32),(0,0),1.2); L=L+.6*(L-cv2.GaussianBlur(L,(0,0),4)); big[...,0]=np.clip(L,0,255); return cv2.cvtColor(big,cv2.COLOR_LAB2RGB),a
if __name__=='__main__':
    for n,f in(('catena',catena),('zapata',zapata),('zapata_foto',zapata_foto),('zapata_cabernet',zapata_cabernet)):
        o,old=f(); Image.fromarray(o).save(f'{D}/rotulo_{n}_hd.png'); print(n,old.shape,o.shape,'cor media',old.reshape(-1,3).mean(0).round(),o.reshape(-1,3).mean(0).round())
