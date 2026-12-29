"""Fase 2: recortes locais. So remove fundo; pixels internos do frasco ficam identicos a foto."""
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
K=lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def big(m):
    n,l,st,_=cv2.connectedComponentsWithStats(m.astype('uint8'),connectivity=4)
    return nd.binary_fill_holes(l==1+st[1:,4].argmax())
def nearest(rgb,src):
    i=nd.distance_transform_edt(~src,return_distances=False,return_indices=True)
    return rgb[i[0],i[1]]
def save(s,rgb,al,note):
    ys,xs=np.where(al>0.02); p=24
    y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    out=np.dstack([rgb,al*255])[y0:y1,x0:x1]
    out=np.pad(out,((p,p),(p,p),(0,0)))
    Image.fromarray(np.clip(out+.5,0,255).astype('uint8'),'RGBA').save(f'cutouts/{s}.png')
    print(s,'bottle',x1-x0,'x',y1-y0,'origin',x0-p,y0-p,note)
def solid(s,rgb,mask,dev=None,al0=None):
    inner=cv2.erode(mask.astype('uint8'),K(2)).astype(bool)
    F=nearest(rgb,inner)
    if al0 is None:
        dF=255-F.min(2); a=np.clip((255-rgb.min(2))/np.maximum(dF,60),0,1)
        band=cv2.dilate(mask.astype('uint8'),K(1)).astype(bool)&~inner
        # silhueta antialias: mistura da mascara suavizada com o alfa medido
        sm=cv2.GaussianBlur(mask.astype(np.float32),(0,0),.9)
        al=np.where(inner,1,np.where(band,np.minimum(a,np.clip(sm*1.5-.3,0,1)),0))
    else: al=np.where(inner,1,np.clip(al0*1.25-.25,0,1)*mask)
    save(s,np.where(inner[...,None],rgb,F),al,'')
R=lambda f:np.array(Image.open('source/'+f).convert('RGB')).astype(np.float32)
# YARA: limiar acima do reflexo do piso
r=R('yara.webp'); d=255-r.min(2)
t=np.full(d.shape,34.); 
xs=np.arange(376,632); ln=905+r[905:935,376:632].sum(2).argmin(0)
c=np.polyfit(xs-504,ln,4)
for _ in range(4):
    e=abs(np.polyval(c,xs-504)-ln); k=e<1.5; c=np.polyfit(xs[k]-504,ln[k],4)
print('yara base fit',k.mean().round(2),np.polyval(c,[-120,0,120]).round(1))
X=np.arange(1000)-504.; Y=np.where(abs(X)<130,np.polyval(c,X)+1.6,np.where(X<0,np.polyval(c,-130),np.polyval(c,130))-1)
t[np.arange(1000)[:,None]>Y[None]]=999
m=big(cv2.morphologyEx((d>t).astype('uint8'),cv2.MORPH_CLOSE,K(1))); m=cv2.morphologyEx(m.astype('uint8'),cv2.MORPH_OPEN,K(5)).astype(bool)
m=cv2.medianBlur(m.astype('uint8'),7).astype(bool)
solid('yara',r,m)
# ASAD: ja vem com alfa
q=np.array(Image.open('source/asad.png').convert('RGBA')).astype(np.float32); a=q[...,3]/255
solid('asad',q[...,:3],big(a>.5),al0=a)
# CLUB DE NUIT
r=np.pad(R('cdn-intense.jpg'),((20,20),(20,20),(0,0)),constant_values=255); d=255-r.min(2)
m=(d>150); m[:920]=(d>110)[:920]
m=big(cv2.morphologyEx(m.astype('uint8'),cv2.MORPH_CLOSE,K(1))); m=cv2.morphologyEx(m.astype('uint8'),cv2.MORPH_OPEN,K(3)).astype(bool)
m=cv2.medianBlur(m.astype('uint8'),9).astype(bool)
solid('cdn-intense',r,m)
# HAWAS: corpo solido + aro de vidro translucido (desmistura do branco)
r=R('hawas-black.jpg'); d=255-r.min(2)
sil=big(cv2.morphologyEx((d>28).astype('uint8'),cv2.MORPH_CLOSE,K(8))); sil=cv2.morphologyEx(sil.astype('uint8'),cv2.MORPH_OPEN,K(5)).astype(bool)
body=big(cv2.morphologyEx((r.max(2)<105).astype('uint8'),cv2.MORPH_OPEN,K(5)))
body_in=cv2.erode(body.astype('uint8'),K(2)).astype(bool)
sat=(r.max(2)-r.min(2))/255.; dark=1-r.max(2)/255.
rim=np.clip(.42+1.5*np.clip(sat-.08,0,1)+1.1*np.clip(dark-.12,0,1),0,.96)
rim=cv2.GaussianBlur(rim.astype(np.float32),(0,0),.8)
w=cv2.GaussianBlur(body_in.astype(np.float32),(0,0),1.2); w=np.where(body_in,1,w)
al=np.maximum(rim,w)
C=nearest(r,cv2.erode(sil.astype('uint8'),K(2)).astype(bool)); C=np.where(cv2.erode(sil.astype('uint8'),K(2)).astype(bool)[...,None],r,C)
edge=np.clip(cv2.GaussianBlur(sil.astype(np.float32),(0,0),1.0)*2-1,0,1)
al*=edge
C=np.where(body_in[...,None],r,C)
rz=sil&~cv2.dilate(body.astype('uint8'),K(3)).astype(bool)&(edge>.95)
# tampa e gargalo sao opacos: mesma borda limpa dos outros frascos (sem franja clara)
cap=(r.max(2)<150)&sil; cap[272:]=False; cap=cv2.medianBlur(cap.astype('uint8'),7).astype(bool)
ci=cv2.erode(cap.astype('uint8'),K(3)).astype(bool); ci[262:272]|=cap[262:272]
CF=nearest(r,ci); ca=np.clip(cv2.GaussianBlur(cap.astype(np.float32),(0,0),.9)*1.6-.45,0,1)
up=np.zeros(cap.shape,bool); up[:266]=True; up[:, :395]&=np.arange(1000)[:,None]<255; up[:,605:]&=np.arange(1000)[:,None]<255
C=np.where((up&~ci)[...,None],CF,np.where((up&ci)[...,None],r,C)); al=np.where(up,ca,al)
save('hawas-black',C,al,f'rim alpha p10/50/90 {np.percentile(al[rz],[10,50,90]).round(2)}')
