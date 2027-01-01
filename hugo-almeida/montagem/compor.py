"""Coloca o 3D no vídeo: atrás da cabeça do Hugo (recorte local), com sombra, e a cena final."""
import subprocess,os,numpy as np,cv2
W,H=1080,1920; T3="_cache/3d/"
CENAS={"logo":(80,120),"cta":(1146,174)}          # cena: (quadro inicial, duração)
ESCALA={"logo":(.65,540,410)}                   # cena: (tamanho, centro x, altura fixa): logo discreta, sem disputar com a fala
SO_ATE={"cta":900}                               # cena: altura até onde o 3D aparece (o WhatsApp, mais abaixo, fica só na cena final)
class Recorte:
    def __init__(s):
        from ai_edge_litert.interpreter import Interpreter
        s.i=Interpreter("montagem/tresd/selfie_segmentation.tflite",num_threads=2); s.i.allocate_tensors(); s.e=s.i.get_input_details()[0]["index"]; s.o=s.i.get_output_details()[0]["index"]; s.ant=None
    def __call__(s,f):
        x=cv2.cvtColor(cv2.resize(f,(256,256),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB).astype(np.float32)[None]/255
        s.i.set_tensor(s.e,x); s.i.invoke(); m=np.squeeze(s.i.get_tensor(s.o)).astype(np.float32)
        # filtro guiado: cola a borda do recorte no cabelo de verdade
        w,h=540,960; g=cv2.cvtColor(cv2.resize(f,(w,h)),cv2.COLOR_BGR2GRAY).astype(np.float32)/255; p=cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC); B=lambda a:cv2.blur(a,(25,25))
        mg,mp=B(g),B(p); a=(B(g*p)-mg*mp)/(B(g*g)-mg*mg+1e-4); q=B(a)*g+B(mp-a*mg)
        q=np.clip((q-.35)/.4,0,1); s.ant=q if s.ant is None else .75*q+.25*s.ant
        return cv2.resize(s.ant,(W,H))
def poe(f,png,masc,forca=.42,esc=None,ate=None):
    o=cv2.imread(png,cv2.IMREAD_UNCHANGED).astype(np.float32)
    if ate: o[ate:]=0
    if esc:   # reduz com a cor já multiplicada pela transparência: sem borda escura
        z,cx,cy=esc; o[...,:3]*=o[...,3:]/255; p=cv2.resize(o,None,fx=z,fy=z,interpolation=cv2.INTER_AREA); h,w=p.shape[:2]
        x,y=round(cx*(1-z)),round(cy*(1-z)); o=np.zeros_like(o); o[y:y+h,x:x+w]=p; o[...,:3]/=np.maximum(o[...,3:]/255,1e-3)
    a=o[...,3:]/255
    liv=1.0 if masc is None else (1-masc)[...,None]
    sb=cv2.GaussianBlur(np.roll(a[...,0],(16,8),(0,1)),(0,0),13)[...,None]*forca*liv
    f=f*(1-sb); a=a*liv; return f*(1-a)+o[...,:3]*a
def atravessa(f,k,entra,luz=.62,zs=.55,ze=.22):
    """Transição: a câmera "entra" pela porta. k 0..1 = força; zoom com rastro + clarão da sala."""
    c=(W*.5,H*.36); z=1+(zs if not entra else ze)*k; r=.16*k; f=f.astype(np.float32); o=np.zeros_like(f); N=25
    for i in range(N):
        e=z*(1+r*i/(N-1)); M=np.float32([[e,0,c[0]*(1-e)],[0,e,c[1]*(1-e)]]); o+=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return o/N*(1-luz*k**2)+np.array([255,252,248],np.float32)*luz*k**2
def faz(ent,leg,sai,FIM,TOT,PASSA,TROCA,FUNDO):
    le=subprocess.Popen(["ffmpeg","-v","error","-i",ent,"-vf","scale=in_color_matrix=bt709:in_range=tv,format=bgr24","-f","rawvideo","-"],stdout=subprocess.PIPE)
    gr=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-vf",f"scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,ass={leg}","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-color_range","tv","-c:v","libx264","-crf","17","-preset","medium","-maxrate","16M","-bufsize","32M",sai],stdin=subprocess.PIPE)
    R={k:Recorte() for k in CENAS}
    fundo=cv2.VideoCapture(FUNDO).read()[1]
    # fundo da cena final: a recepção da clínica, desfocada e no azul da logo
    b=cv2.GaussianBlur(fundo,(0,0),26).astype(np.float32)/255; l=b.mean(2,keepdims=True); b=(.45*b+.55*l)*np.array([.62,.30,.16],np.float32)+np.array([.085,.03,.012],np.float32)
    yy,xx=np.mgrid[0:H,0:W]; v=1-.55*np.clip(((xx-W/2)/(W*.9))**2+((yy-H/2)/(H*.62))**2,0,1); b=b*v[...,None]*255
    n=0
    while n<TOT:
        d=le.stdout.read(W*H*3); f=np.frombuffer(d,np.uint8).reshape(H,W,3) if len(d)==W*H*3 else None
        g=f
        for k,(i,q) in CENAS.items():
            if i<=n<i+q:
                m=R[k](f); m[1000:]=0
                g=poe(f.astype(np.float32),f"{T3}{k}_{n-i:04d}.png",m,esc=ESCALA.get(k),ate=SO_ATE.get(k))
        if PASSA-10<=n<PASSA: g=atravessa(f,((n-PASSA+11)/10)**2,False)
        elif PASSA<=n<PASSA+8: g=atravessa(f,(1-(n-PASSA+1)/9)**2,True)
        for q in TROCA:   # troca rápida: zoom com rastro, sem clarão
            if q-5<=n<q: g=atravessa(g,((n-q+6)/5)**2,False,0,.30)
            elif q<=n<q+6: g=atravessa(g,(1-(n-q+1)/7)**2,True,0,.30,.16)
        if n>=FIM:
            z=1.06+.0006*(n-FIM); M=np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]); c=cv2.warpAffine(b.astype(np.float32),M,(W,H),flags=cv2.INTER_LINEAR)
            c+=np.random.default_rng(n).normal(0,1.1,(H,W,1)).astype(np.float32)   # grão fino: evita faixas no degradê
            c=poe(c,f"{T3}fim_{n-FIM:04d}.png",None,.5); t=min(1,(n-FIM+1)/9)
            g=c if f is None or t>=1 else f*(1-t)+c*t
        gr.stdin.write(np.clip(g,0,255).astype(np.uint8).tobytes()); n+=1
    gr.stdin.close(); le.stdout.close(); le.terminate(); assert gr.wait()==0
