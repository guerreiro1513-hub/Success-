"""Quadros intermediarios (fluxo optico entre quadros-chave), textos, acabamento e exportacao.
uso: montagem.py <quadros> <saida.mp4|pasta/> [q1,q2,...]"""
import sys,os,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from filme import PL,quadros,FPS,suave
D=os.path.dirname(os.path.abspath(__file__)); W,H,N=1080,1920,600; cv2.setNumThreads(2)
F=lambda n,s:ImageFont.truetype(f'{D}/fontes/{n}.ttf',s); SER='cormorant-garamond-latin-600-normal'; ITA='cormorant-garamond-latin-600-italic'; SAN='montserrat-latin-500-normal'
OURO=(226,192,132); CREME=(250,241,224)
# (inicio, fim, y central, texto, fonte, tamanho, espaco entre letras, cor)
T=[(12,92,300,'Vinhos argentinos',SER,104,1,CREME),(20,92,392,'PARA MOMENTOS ESPECIAIS',SAN,30,8,OURO),
 (200,279,262,'D.V. Catena',SER,120,1,CREME),(208,279,366,'CABERNET  ·  MALBEC',SAN,33,9,OURO),(216,279,424,'Argentina',ITA,46,1,CREME),
 (380,459,262,'Angelica Zapata',SER,118,1,CREME),(388,459,366,'MALBEC',SAN,33,11,OURO),(396,459,424,'Argentina',ITA,46,1,CREME),
 (476,600,278,'D.V. Catena',SER,92,1,CREME),(484,600,356,'&',ITA,56,0,OURO),(490,600,438,'Angelica Zapata',SER,92,1,CREME),
 (500,600,1528,'VENDA PROIBIDA PARA MENORES DE 18 ANOS',SAN,28,2,CREME),(500,600,1580,'BEBA COM MODERAÇÃO',SAN,28,4,CREME)]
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
    return 1-.42*a*np.exp(-(((yy-345)/215)**2))[...,None] if a>0 else 1
def le(p): return cv2.imread(p)[...,::-1].copy()
def fluxo(a,b):
    g=[cv2.createCLAHE(3,(8,8)).apply(cv2.cvtColor(x,cv2.COLOR_RGB2GRAY)) for x in(a,b)]; d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1); return d.calc(g[0],g[1],None),d.calc(g[1],g[0],None)
GX,GY=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
def meio(a,b,fab,fba,t):
    A=cv2.remap(a,GX-t*fab[...,0],GY-t*fab[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); B=cv2.remap(b,GX-(1-t)*fba[...,0],GY-(1-t)*fba[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); return A*(1-t)+B*t
def acaba(x,k):
    x=x*VIN*sombra(k)
    for (i,f,y,tx,fn,sz,sp,c),(m,sh,cor,tw) in zip(T,LN):
        if not i<=k<f: continue
        a=suave(min(1,(k-i+1)/16)); a*=1 if f==N else suave(min(1,(f-k)/8)); dy=int(round(14*(1-suave(min(1,(k-i+1)/20))))); y0=int(y-sz+dy); s=slice(y0,y0+m.shape[0]); r=x[s]; r=r*(1-.55*a*sh[...,None]); x[s]=r*(1-a*m[...,None])+cor*a*m[...,None]
    g=np.random.default_rng(k).normal(0,1.5,(H//1,W)).astype(np.float32)[...,None]; x=x+g
    if k<10: x=x*suave((k+1)/10)
    if k>=N-12: x=x*suave((N-1-k)/12)
    return np.clip(x,0,255).astype(np.uint8)
def main(q,out,sel=None):
    if sel is None: ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',out],stdin=subprocess.PIPE)
    else: os.makedirs(out,exist_ok=True)
    for p in PL:
        ks=quadros(p)
        for a,b in zip(ks,ks[1:]):
            r=[k for k in range(a,b+(b==ks[-1])) if sel is None or k in sel]
            if not r or not all(os.path.exists(f'{q}/{z:04d}.png') for z in(a,b)): 
                assert sel is not None or not r; continue
            A,B=le(f'{q}/{a:04d}.png'),le(f'{q}/{b:04d}.png'); fl=fluxo(A,B) if any(a<k<b for k in r) else (0,0)
            for k in r:
                x=A.astype(np.float32) if k==a else B.astype(np.float32) if k==b else meio(A,B,*fl,(k-a)/(b-a)); x=acaba(x,k)
                if sel is None: ff.stdin.write(x.tobytes())
                else: Image.fromarray(x).save(f'{out}/m{k:04d}.jpg',quality=92)
    if sel is None: ff.stdin.close(); assert ff.wait()==0
if __name__=='__main__': main(sys.argv[1],sys.argv[2],set(map(int,sys.argv[3].split(','))) if len(sys.argv)>3 else None)
