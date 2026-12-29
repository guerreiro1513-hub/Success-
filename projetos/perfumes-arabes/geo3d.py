"""Modelos 3D dos 4 frascos: volume construido a partir da silhueta + foto projetada. A foto nao e' redesenhada."""
import numpy as np,cv2,json,base64
from PIL import Image
from scipy.ndimage import gaussian_filter1d as gf, map_coordinates, gaussian_filter
A='composition/assets/'; OUT={}
def grid(P,U,M,closed=True):            # P (r,c,3) linhas x colunas
    r,c=P.shape[:2]; du=np.roll(P,-1,1)-np.roll(P,1,1) if closed else np.gradient(P,axis=1); dv=np.gradient(P,axis=0)
    n=np.cross(du,dv); n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-9
    i=np.arange(r-1)[:,None]; j=np.arange(c if closed else c-1)[None]; j2=(j+1)%c
    a,b,d,e=i*c+j,i*c+j2,(i+1)*c+j,(i+1)*c+j2
    f=np.stack([a,d,b,b,d,e],-1).reshape(-1,3)
    return [P.reshape(-1,3),n.reshape(-1,3),U.reshape(-1,2),M.reshape(-1,1),f]
def orient(m,outward):                  # garante normais para fora
    P,n,U,M,f=m; s=np.sign((n*outward(P)).sum(1)); 
    if np.median(s)<0: n=-n; f=f[:,::-1]
    return [P,n,U,M,f]
def fan(ring,normal,uv,mat,up):
    c=ring.mean(0); P=np.vstack([ring,c]); k=len(ring); i=np.arange(k); f=np.stack([i,(i+1)%k,np.full(k,k)],1)
    v=np.cross(P[f[0,1]]-P[f[0,0]],P[k]-P[f[0,0]]); f=f if v@normal>0 else f[:,::-1]
    return [P,np.tile(normal,(k+1,1)),np.tile(uv,(k+1,1)),np.full((k+1,1),mat),f]
def join(ms):
    o=0;R=[[],[],[],[],[]]
    for m in ms:
        for q in range(4): R[q].append(m[q])
        R[4].append(m[4]+o); o+=len(m[0])
    return [np.vstack(x) for x in R]
def pack(name,parts,H,tex):
    d={'H':H,'tex':tex,'parts':[]}
    for kind,m in parts:
        v=np.hstack(m[:4]).astype('<f4'); f=m[4].astype('<u4'); d['parts'].append({'k':kind,'v':base64.b64encode(v.tobytes()).decode(),'i':base64.b64encode(f.tobytes()).decode(),'n':int(f.size)})
        print(name,kind,len(v),'vert',len(f),'tri',m[0].min(0).round(),m[0].max(0).round())
    OUT[name]=d
def rgba(s):
    return np.array(Image.open(f'cutouts/{s}.png')).astype(np.float32)
def edges(al,th=.5):
    r=np.where((al>th).any(1))[0]; L=np.array([np.argmax(al[y]>th) for y in r]); R=np.array([al.shape[1]-1-np.argmax(al[y,::-1]>th) for y in r]); return r,L.astype(float),R.astype(float)
TH=np.linspace(0,2*np.pi,200,endpoint=False)
XB=.62
def smooth_keep(r,t,sg=7):  # alisa o serrilhado de pixel da silhueta sem borrar os degraus reais
    g=np.abs(np.gradient(gf(t,1.0))); st=gf((np.array([g[max(0,i-6):i+7].max() for i in range(len(g))])>.75).astype(float),3).clip(0,1); return gf(t,sg,mode='nearest')*(1-st)+t*st
def se(e): c,s=np.cos(TH),np.sin(TH); return np.sign(s)*np.abs(s)**(2/e),np.sign(c)*np.abs(c)**(2/e)   # x,z  (theta=0 = frente)

def curved(s,band,med,metal,depth,topuv,mat):
    c=rgba(s); h,w=c.shape[:2]; al=c[...,3]/255; r,L,R=edges(al); cx=np.median((L+R)/2); tot=np.minimum(R-cx,cx-L)
    L=None; body=tot.copy(); y0,y1=band; b=(r>=y0)&(r<=y1); body[b]=np.interp(r[b],[y0-6,y1+6],[tot[r==y0-6][0],tot[r==y1+6][0]])
    yy,xx=np.mgrid[:h,:w]; mk=metal(c[...,:3]).astype('uint8'); mk[:y0]=0; mk[y1:]=0
    n,l,st,_=cv2.connectedComponentsWithStats(mk); mk=np.isin(l,[i for i in range(1,n) if st[i,4]>1500]).astype(np.float32)
    mk=cv2.morphologyEx(mk,cv2.MORPH_CLOSE,np.ones((9,9)))
    rr=np.hypot(xx-med[0],yy-med[1]); disc=(rr<med[2]).astype(np.float32); mk=np.maximum(mk,disc)
    mk=np.maximum(mk,(np.abs(xx-cx)>np.interp(yy[:,0],r,body)[:,None]-3)*((yy>y0)&(yy<y1))*(al>.5)*(cv2.dilate(mk,np.ones((1,15)))>0))
    hm=gaussian_filter(mk,1.6)*9+gaussian_filter(disc,1.4)*8
    met=metal(c[...,:3]).astype(np.float32); met=np.maximum(gaussian_filter(met,1),0)
    # as bordas reais (degraus da tampa) ficam nitidas: linhas extras onde a largura muda rapido
    tot=smooth_keep(r,tot); body=smooth_keep(r,body)
    q=np.unique(np.concatenate([r[::2],r[np.abs(np.gradient(tot))>1.2],r[-1:]])); T=np.interp(q,r,tot); Bd=np.interp(q,r,gf(body,1.0)); T=np.maximum(T,Bd-1)
    global TH; T0=TH; f=lambda t:np.sign(np.sin(t))*np.abs(np.sin(t))**(2/2.35)-XB
    from scipy.optimize import brentq
    tj=brentq(f,np.pi/2+.01,np.pi-.01); TH=np.sort(np.r_[T0,tj,tj,2*np.pi-tj,2*np.pi-tj]); X,Z=se(2.35); ia=np.where(np.isclose(TH,tj))[0]; ib=np.where(np.isclose(TH,2*np.pi-tj))[0]
    bk=np.zeros(len(TH),bool); bk[ia[1]:ib[0]+1]=True
    u=cx+X[None]*(T[:,None]-3); v=np.repeat(q[:,None],len(TH),1).astype(float); SW=64
    eR,eL=[cx+k*XB*(T-3) for k in(1,-1)]; mixb=((XB-X)/(2*XB)).clip(0,1)[None]
    sb=lambda I:map_coordinates(I,[q.astype(float),eR],order=1)[:,None]*(1-mixb)+map_coordinates(I,[q.astype(float),eL],order=1)[:,None]*mixb
    d=np.where(bk,sb(hm),map_coordinates(hm,[v,u],order=1)); m=np.where(bk,sb(met),map_coordinates(met,[v,u],order=1)); WT=w+SW; ut=np.where(bk,w+2+(SW-5)*mixb,u)
    rad=Bd[:,None]+d; base=r[-1]
    P=np.stack([X[None]*rad,base-v,Z[None]*rad*depth],-1)
    G=orient(grid(P,np.stack([(ut+.5)/WT,(v+.5)/h],-1),mat+(1-mat)*np.clip(m,0,1)),lambda p:p*[1,0,1])
    G[1]=G[1]
    tu=np.array([topuv[0]/WT,topuv[1]/h]); TH=T0
    pack(s,[('solid',join([G,fan(P[0],np.array([0,1.,0]),tu,mat*.7,1),fan(P[-1],np.array([0,-1.,0]),tu,.1,0)]))],float(base-r[0]),s+'-tex.png')
    # textura opaca com a borda estendida
    ins=cv2.erode((al>.98).astype('uint8'),np.ones((3,3))); _,lab=cv2.distanceTransformWithLabels(1-ins,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    ys,xs=np.where(ins>0); lut=np.zeros((lab.max()+1,2),int); lut[lab[ys,xs]]=np.stack([ys,xs],1); k=lut[lab]
    tx=c[k[...,0],k[...,1],:3]; full=np.arange(h).astype(float); tt=np.interp(full,q,T)-3; mm=np.linspace(0,1,SW-4)[None,:,None]
    sd=[np.stack([gf(map_coordinates(tx[...,i],[full,cx+g*XB*tt],order=1),.6) for i in range(3)],-1)[:,None] for g in(1,-1)]; st=sd[0]*(1-mm)+sd[1]*mm; st=np.concatenate([st[:,:1]]*2+[st]+[st[:,-1:]]*2,1)
    Image.fromarray(np.concatenate([tx,st],1).clip(0,255).astype('uint8')).save(A+s+'-tex.png')
curved('asad',(425,688),(255,552,71),lambda c:(c.max(2)-c.min(2)>45)&(c.max(2)>85),.84,(120,130),.22)
curved('yara',(352,594),(234,482,60),lambda c:(c.max(2)-c.min(2)<26),.84,(190,60),.34)

# ---------- HAWAS: bloco de vidro + miolo escuro + tampa torneada ----------
def contour(mask,n=420,sm=2.5):
    k,_=cv2.findContours(mask.astype('uint8'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); k=max(k,key=cv2.contourArea)[:,0].astype(float)
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([k,k[:1]]),axis=0).T))]; t=np.linspace(0,s[-1],n,endpoint=False); k=np.vstack([k,k[:1]])
    p=np.stack([gf(np.interp(t,s,k[:,i]),sm,mode='wrap') for i in(0,1)],1); g=np.roll(p,-1,0)-np.roll(p,1,0); nn=np.stack([g[:,1],-g[:,0]],1); nn/=np.linalg.norm(nn,axis=1,keepdims=True)
    if ((p-p.mean(0))*nn).sum()<0: nn=-nn
    return p,nn
def slab(p,nn,D,Rr,cx,base,w,h,mat,pillow=5,uvc=None,ins=7):
    rows=[];uv=[]; ph=np.linspace(0,np.pi/2,10); cen=p.mean(0)
    prof=[(Rr*(1-np.cos(a)),D/2-Rr+Rr*np.sin(a)) for a in ph]
    front=[p-nn*i for i,_ in prof]; fz=[z for _,z in prof]
    core=front[-1]
    for s in np.linspace(1,0,14)[1:]: front.append(cen+(core-cen)*s); fz.append(D/2+pillow*(1-s*s))
    allp=[(q,-z) for q,z in zip(front[::-1],fz[::-1])]+[(q,z) for q,z in zip(front,fz)]
    P=np.array([np.c_[q[:,0]-cx,base-q[:,1],np.full(len(q),z)] for q,z in allp])
    def clb(q):
        dist=((q-p)*-nn).sum(1); return p-nn*np.clip(np.maximum(dist,ins),0,ins+3)[:,None]
    def cl(q):                                           # uv: projecao frontal, recuada na borda
        dist=((q-p)*-nn).sum(1); return q-nn*np.clip(ins-dist,0,ins)[:,None]
    U=np.array([ ((cl(q) if z>0 else clb(q))+.5)/[w,h] for q,z in allp])
    if uvc is not None: U[:]=np.array(uvc)/[w,h]
    MM=np.full(P.shape[:2],mat)
    if uvc is None: MM[:13]=.10; MM[13]=.55
    return orient(grid(P,U,MM),lambda P:P-P.mean(0))
s='hawas-black'; c=rgba(s); h,w=c.shape[:2]; al=c[...,3]/255; r,L,R=edges(al,.3); base=float(r[-1]); cx=float((L[r>400]+R[r>400]).mean()/2); sh=262-35
m=(al>.3); m[:sh]=0; p,nn=contour(m); dk=(c[...,:3].max(2)<105)&(al>.9); dk[:sh+6]=0
dk=cv2.morphologyEx(dk.astype('uint8'),cv2.MORPH_OPEN,np.ones((9,9))); dk=cv2.morphologyEx(dk,cv2.MORPH_CLOSE,np.ones((41,41))); dk[:sh+6]=0; p2,n2=contour(dk,sm=5)
glass=slab(p,nn,186,58,cx,base,w,h,1.); core=slab(p2,n2,112,40,cx,base,w,h,.5,3,uvc=(330,560))
q=r[r<sh+10]; cc=(L+R)/2; X,Z=np.sin(TH),np.cos(TH); cxx=np.median(cc[r<sh-10]); half=np.interp(q,r,smooth_keep(r,(R-L)/2,3)); half[q>=sh-3]=np.interp(sh-6,r,(R-L)/2)
off=np.interp(q,r,gf(cc,6))-cxx; off[q>=sh-12]=off[q<sh-12][-1]
u=cxx+off[:,None]+X[None]*(half[:,None]-3); v=np.repeat(q[:,None],len(TH),1).astype(float)
P=np.stack([X[None]*half[:,None]+off[:,None]+cxx-cx,base-v,Z[None]*half[:,None]*.94],-1)
cap=orient(grid(P,np.stack([(u+.5)/w,(v+.5)/h],-1),np.repeat(np.where(q[:,None]>165,.75,.12),len(TH),1)),lambda p:(p-[cxx-cx,0,0])*[1,0,1])
pack(s,[('solid',join([core,cap,fan(P[0],np.array([0,1.,0]),np.array([280/w,60/h]),.1,1)])),('glass',glass)],base-r[0],s+'-tex.png')
Image.fromarray(c.astype('uint8'),'RGBA').save(A+s+'-tex.png')

# ---------- CLUB DE NUIT: caixas com frente e lateral retificadas da foto ----------
im=cv2.imread('source/cdn-intense.jpg'); K=2; AT=np.full((1500,2000,3),24,np.uint8); W,HB,D=515,713,215; CW,CH,CD=217,166,196
def put(src,x,y,w_,h_):
    M=cv2.getPerspectiveTransform(np.float32(src),np.float32([[0,0],[w_*K,0],[w_*K,h_*K],[0,h_*K]])); AT[y*K:(y+h_)*K,x*K:(x+w_)*K]=cv2.warpPerspective(im,M,(w_*K,h_*K),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); return M
F=put([(93,234),(576,246),(575,928),(93,946)],0,0,W,HB); put([(9,242),(84,234),(84,943),(9,917)],520,0,D,HB)
put([(225,9),(424,17),(423,174),(225,165)],740,0,CW,CH); put([(121,25),(217,9),(217,164),(120,176)],740,170,CD,CH); put([(163,196),(383,196),(383,224),(163,224)],740,345,220,28); put([(190,180),(347,180),(347,188),(190,188)],740,380,157,8)
aw,ah=AT.shape[1]/K,AT.shape[0]/K; PL=np.array([970/aw,690/ah]); PQ=lambda i,j:PL+np.array([(i*24-12)/aw,(j*50-25)/ah])
def box(x0,x1,y0,y1,z0,z1,b,front,left,mat):
    ms=[]; ax=[np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,1.])]; lo=np.array([x0,y0,z0]);hi=np.array([x1,y1,z1])
    def quad(pts,ns,uv,m,out):
        P=np.array(pts); f=np.array([[0,1,2],[0,2,3]]); v=np.cross(P[1]-P[0],P[2]-P[0]); f=f if v@out>0 else f[:,::-1]; ms.append([P,np.array(ns),np.array(uv),np.full((4,1),m),f])
    for a in range(3):
        o=[i for i in range(3) if i!=a]
        for s_ in(-1,1):
            n=ax[a]*s_; pts=[]; uv=[]
            for i,j in((0,0),(1,0),(1,1),(0,1)):
                q=np.zeros(3); q[a]=hi[a] if s_>0 else lo[a]; q[o[0]]=[lo[o[0]]+b,hi[o[0]]-b][i]; q[o[1]]=[lo[o[1]]+b,hi[o[1]]-b][j]; pts.append(q)
                fx=(q-lo)/(hi-lo)
                if a==2 and s_>0: uv.append([(front[0]+fx[0]*front[2])/aw,(front[1]+(1-fx[1])*front[3])/ah])
                elif a==0 and s_<0: uv.append([(left[0]+fx[2]*left[2])/aw,(left[1]+(1-fx[1])*left[3])/ah])
                else: uv.append(PQ(i,j))
            quad(pts,[n]*4,uv,mat,n)
    for a in range(3):
        o=[i for i in range(3) if i!=a]
        for s0 in(-1,1):
            for s1 in(-1,1):
                n0,n1=ax[o[0]]*s0,ax[o[1]]*s1; e=lambda i,k:np.array([ (lo[a]+b if i==0 else hi[a]-b) if d==a else ((hi if (s0 if d==o[0] else s1)>0 else lo)[d]-(b*(s0 if d==o[0] else s1) if (d==o[1])==(k==0) else 0)) for d in range(3)])
                quad([e(0,0),e(1,0),e(1,1),e(0,1)],[n0,n0,n1,n1],[PQ(0,0),PQ(1,0),PQ(1,1),PQ(0,1)],.9,n0+n1)
    return join(ms)
def cyl(cx_,cz,y0,y1,rad,uvb,mat):
    v=np.array([y1,y0]); P=np.stack([np.repeat((np.sin(TH)*rad+cx_)[None],2,0),np.repeat(v[:,None],len(TH),1).astype(float),np.repeat((np.cos(TH)*rad+cz)[None],2,0)],-1)
    U=np.stack([np.repeat((uvb[0]+uvb[2]*(.5+.47*np.sin(TH)))[None],2,0)/aw,np.repeat(np.array([uvb[1]+1,uvb[1]+uvb[3]-1])[:,None],len(TH),1)/ah],-1)
    g=orient(grid(P,U,np.full(P.shape[:2],mat)),lambda p:(p-[cx_,0,cz])*[1,0,1]); return join([g,fan(P[0],np.array([0,1.,0]),PL,mat,1),fan(P[1],np.array([0,-1.,0]),PL,mat,0)])
bx=box(-W/2,W/2,0,HB,-D/2,D/2,5,(0,0,W,HB),(520,0,D,HB),.55); y=HB
c1=cyl(0,0,y,y+36,104,(740,345,220,28),.8); c2=cyl(0,0,y+36,y+60,76,(740,380,157,8),.8); cb=box(-CW/2,CW/2,y+59,y+59+CH,-CD/2,CD/2,4,(740,0,CW,CH),(740,170,CD,CH),.55)
# medalhao: disco solto, em relevo
circ=cv2.perspectiveTransform(np.float32([[[353+82*np.cos(t),514+85*np.sin(t)] for t in TH]]),F)[0]/K; mc=circ.mean(0); mr=np.abs(circ-mc).max(0)
ring=lambda k:np.c_[np.sin(TH)*mr[0]*k,np.cos(TH)*mr[1]*k]
zz=[(1,D/2),(1,D/2+11),(.975,D/2+14)]+[(k,D/2+14) for k in(.9,.6,.3,.001)]
P=np.array([np.c_[ring(k)[:,0]+mc[0]-W/2,HB-mc[1]+ring(k)[:,1],np.full(len(TH),z)] for k,z in zz]); U=np.array([np.c_[(mc[0]+ring(min(k,.97))[:,0])/aw,(mc[1]-ring(min(k,.97))[:,1])/ah] for k,z in zz])
md=orient(grid(P,U,np.full(P.shape[:2],.45)),lambda p:p-[mc[0]-W/2,HB-mc[1],D/2]); md[1]=md[1].copy(); md[1][3*len(TH):]=[0,0,1.]
Image.fromarray(cv2.cvtColor(AT,cv2.COLOR_BGR2RGB)).save(A+'cdn-intense-tex.png')
pack('cdn-intense',[('solid',join([bx,c1,c2,cb,md]))],HB+59+CH,'cdn-intense-tex.png')
open(A+'geo.js','w').write('window.GEO='+json.dumps(OUT)+';')
