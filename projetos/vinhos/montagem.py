"""Quadros intermediarios (fluxo optico entre quadros-chave), textos, acabamento e exportacao.
uso: montagem.py <quadros> <saida.mp4|pasta/> [q1,q2,...]"""
import sys,os,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from rotulo_nitido import aplica,mascara
from filme import PL,quadros,FPS,suave,camera
D=os.path.dirname(os.path.abspath(__file__)); W,H,N=1080,1920,456; cv2.setNumThreads(1)
F=lambda n,s:ImageFont.truetype(f'{D}/fontes/{n}.ttf',s); SER='cormorant-garamond-latin-600-normal'; ITA='cormorant-garamond-latin-600-italic'; SAN='montserrat-latin-500-normal'
OURO=(226,192,132); CREME=(250,241,224)
# tempo do filme -> quadro da cena: cortes a cada compasso (100 bpm: 2,0 4,4 6,8 9,2 11,6 s). plano: (inicio, fim, quadro inicial, quadro final)
TL={'p1':(0,60,42,95),'p2':(60,132,100,185),'p3':(132,204,192,270),'p4':(204,276,288,365),'p5':(276,348,372,450),'p6':(348,456,468,594)}
def cena(p,k): a,b,c,d=TL[p]; x=c+(k-a)*(d-c)/(b-1-a); return int(round(x)) if abs(x-round(x))<1e-6 else x
nome=lambda x:f'{x:04d}' if isinstance(x,int) else f'{x:08.3f}'
# (inicio, fim, y central, texto, fonte, tamanho, espaco entre letras, cor)
T=[(4,56,158,'Vinhos argentinos',SER,92,1,CREME),
 (136,202,262,'D.V. Catena',SER,120,1,CREME),(140,202,366,'CABERNET  ·  MALBEC',SAN,33,9,OURO),(144,202,424,'Argentina',ITA,46,1,CREME),
 (280,346,262,'Angelica Zapata',SER,118,1,CREME),(286,346,372,'Argentina',ITA,50,1,CREME),
 (352,N,196,'D.V. Catena',SER,88,1,CREME),(356,N,264,'&',ITA,46,0,OURO),(360,N,334,'Angelica Zapata',SER,88,1,CREME),
 (366,N,440,'VENDA PROIBIDA PARA MENORES DE 18 ANOS',SAN,31,1.5,CREME),(366,N,490,'BEBA COM MODERAÇÃO',SAN,31,3,CREME)]
def linha(tx,fn,sz,sp,cor):
    f=F(fn,sz); w=[f.getlength(c)+sp for c in tx]; tw=sum(w)-sp; assert tw<W-150,(tx,tw); im=Image.new('L',(W,sz*2),0); d=ImageDraw.Draw(im); x=(W-tw)/2
    for i,c in enumerate(tx): d.text((x+sum(w[:i]),sz),c,255,font=f,anchor='lm')
    sh=np.asarray(im.filter(ImageFilter.GaussianBlur(max(10,sz/5))),float)/255; return np.asarray(im,float)/255,np.clip(sh*1.5,0,1),np.array(cor,float),tw
LN=[linha(*t[3:]) for t in T]
yy,xx=np.mgrid[0:H,0:W]; VIN=(1-.30*np.clip((((xx-W/2)/(W*.72))**2+((yy-H/2)/(H*.66))**2)-.25,0,1))[...,None]
def sombra(k):
    """escurece de leve a area do texto"""
    a=0
    for (i,f,y,*_) in T:
        if y<700: a=max(a,min(1,max(0,(k-i+4)/16)),0) if i-4<=k<f else a
    for (i,f,y,*_) in T:
        if y<700 and i-4<=k<f and f<N: a=min(a,(f-k)/8)
    return 1-.32*a*np.exp(-(((yy-345)/215)**2))[...,None] if a>0 else 1
def le(p): return cv2.imread(p)[...,::-1].copy()
GX,GY=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
def pos3d(k):
    import OpenEXR
    c=OpenEXR.File(f'{PD}/{nome(k)}.exr').channels(); v=c['RGB'].pixels if 'RGB' in c else np.stack([c[z].pixels for z in 'RGB'],-1); return v.astype(np.float32)-100
def base(p,k):
    C,T=map(np.array,camera(p,k)); f=T-C; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); return C,f,r,np.cross(r,f),PL[p][5]/36*H
def proj(P,cm):
    C,f,r,u,k=cm; d=P-C.astype(np.float32); z=d@f.astype(np.float32); return (W/2-.5+k*(d@r.astype(np.float32))/z).astype(np.float32),(H/2-.5-k*(d@u.astype(np.float32))/z).astype(np.float32),z
def leva(img,Pk,Pt,cm,zf=None):
    """traz o quadro-chave para o instante t pela geometria; confianca 0 onde o ponto estava escondido"""
    x,y,z=proj(Pt,cm)
    if zf:  # fundo desfocado: campo de movimento suave, sem recorte seco entre camadas do fundo
        m=np.clip((z/zf-1.22)/.25,0,1).astype(np.float32); nb=lambda v:cv2.resize(cv2.GaussianBlur(cv2.resize(v,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),9),(W,H),interpolation=cv2.INTER_LINEAR); n=nb(m)+1e-3
        x=x*(1-m)+(GX+nb((x-GX)*m)/n)*m; y=y*(1-m)+(GY+nb((y-GY)*m)/n)*m
    I=cv2.remap(img,x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); Q=cv2.remap(Pk,x,y,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
    e=np.abs((Q-cm[0].astype(np.float32))@cm[1].astype(np.float32)-z)/z; fora=(x<0)|(y<0)|(x>W-1)|(y>H-1); c=(e<.012)
    if zf: c|=(z>zf*1.3)&((Q-cm[0].astype(np.float32))@cm[1].astype(np.float32)>zf*1.3)
    c=(c&~fora).astype(np.float32); c=cv2.blur(cv2.erode(c,np.ones((3,3))),(3,3))
    if zf: g=np.clip(cv2.GaussianBlur(cv2.copyMakeBorder(c,40,40,40,40,cv2.BORDER_CONSTANT,value=0),(0,0),12)[40:-40,40:-40]*2-1,0,1); c=c*(1-m)+c*(.03+g)/1.03*m
    return I,c
def meio(p,A,B,a,b,k):
    t=(k-a)/(b-a); Pt=pos3d(k); zf=lambda q:-camera(p,q)[0][1] if p in('p2','p4') else None; IA,ca=leva(A,pos3d(a),Pt,base(p,a),zf(a)); IB,cb=leva(B,pos3d(b),Pt,base(p,b),zf(b))
    # papel do rotulo nao vaza para o vidro/fundo ao lado: descarta origem que encosta no rotulo quando o destino esta fora dele
    Lt=mascara(Pt,p);
    if Lt.any():
        for z,cc in((a,ca),(b,cb)):
            Pz=pos3d(z); X,Y,_=proj(Pt,base(p,z)); lz=cv2.dilate(mascara(Pz,p).astype(np.uint8),np.ones((3,3))); cc[(cv2.remap(lz,X,Y,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)>0)&~Lt]=0
    calmo=1-cv2.blur((cv2.dilate(Lt.astype(np.uint8),np.ones((9,41)))>0).astype(np.float32),(9,9))
    # sobra: reflexos andam diferente da superficie; alinha com fluxo pequeno e suave
    ga,gb=[cv2.cvtColor(np.clip(i,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY) for i in(IA,IB)]; d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); w=np.minimum(ca,cb)*calmo
    f=cv2.GaussianBlur(np.clip(d.calc(ga,gb,None),-14,14),(0,0),3)*w[...,None]; g=cv2.GaussianBlur(np.clip(d.calc(gb,ga,None),-14,14),(0,0),3)*w[...,None]
    IA=cv2.remap(IA,GX-t*f[...,0],GY-t*f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); IB=cv2.remap(IB,GX-(1-t)*g[...,0],GY-(1-t)*g[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    u=(1-t)*(ca+.004); v=t*(cb+.004); R=(IA*u[...,None]+IB*v[...,None])/(u+v)[...,None]
    # escondido nos dois: preenche com a vizinhanca valida; contorno: mediana + leve suavizacao
    c=np.maximum(ca,cb); n=cv2.GaussianBlur(c,(0,0),3); f=cv2.GaussianBlur(R*c[...,None],(0,0),3)/(n[...,None]+1e-4); m=((1-np.clip(c*1.6,0,1))*np.clip(n*8,0,1))[...,None]; R=R*(1-m)+f*m
    C,fw=base(p,k)[:2]; z=((Pt-C.astype(np.float32))@fw.astype(np.float32)); z=np.minimum(z,zf(k)*1.3) if zf(k) else z; K=np.ones((3,3)); q=((cv2.dilate(z,K)-cv2.erode(z,K))/z>.02).astype(np.float32); q=np.clip(cv2.GaussianBlur(cv2.dilate(q,K),(0,0),1)*1.3,0,1)[...,None]
    q=q*(1-(cv2.dilate(Lt.astype(np.uint8),np.ones((3,5)))>0)[...,None]); M=cv2.GaussianBlur(cv2.medianBlur(np.clip(R,0,255).astype(np.uint8),5),(0,0),.7).astype(np.float32); return R*(1-q)+M*q
def acaba(x,k):
    y=x.max(2,keepdims=True)/255; x=x*((1-np.exp(-.95*y))/(1-np.exp(-.95))+1e-4)/(y+1e-4)*np.array([1.0,.965,.96],np.float32); x=x*VIN*sombra(k)
    for (i,f,y,tx,fn,sz,sp,c),(m,sh,cor,tw) in zip(T,LN):
        if not i<=k<f: continue
        a=suave(min(1,(k-i+1)/16)); a*=1 if f==N else suave(min(1,(f-k)/8)); dy=int(round(14*(1-suave(min(1,(k-i+1)/20))))); y0=int(y-sz+dy); s=slice(y0,y0+m.shape[0]); r=x[s]; r=r*(1-.55*a*sh[...,None]); x[s]=r*(1-a*m[...,None])+cor*a*m[...,None]
    g=np.random.default_rng(k).normal(0,1.5,(H//1,W)).astype(np.float32)[...,None]; x=x+g
    if k<5: x=x*suave((k+1)/5)
    if k>=N-12: x=x*suave((N-1-k)/12)
    return np.clip(x,0,255).astype(np.uint8)
def main(q,out,sel=None):
    global PD; PD=q.rstrip('/')+'/../p'
    if sel is None: ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',out],stdin=subprocess.PIPE)
    else: os.makedirs(out,exist_ok=True)
    for p in PL:
        ks=quadros(p); C={}
        for k in range(*TL[p][:2]):
            if sel is not None and k not in sel: continue
            x=cena(p,k); a=max(z for z in ks if z<=x); b=min([z for z in ks if z>x] or [a])
            C={z:C[z] if z in C else le(f'{q}/{z:04d}.png') for z in(a,b)}
            y=C[a].astype(np.float32) if x==a else meio(p,C[a],C[b],a,b,x); y=aplica(y,pos3d(x),p) if p!='p1' else y; y=acaba(y,k); PNG=os.environ.get('PNG')
            if sel is None: ff.stdin.write(y.tobytes())
            elif PNG: Image.fromarray(y).save(f'{out}/{k:04d}.png',compress_level=1)
            else: Image.fromarray(y).save(f'{out}/m{k:04d}.jpg',quality=92)
    if sel is None: ff.stdin.close(); assert ff.wait()==0
if __name__=='__main__': main(sys.argv[1],sys.argv[2],set(map(int,sys.argv[3].split(','))) if len(sys.argv)>3 else None)
