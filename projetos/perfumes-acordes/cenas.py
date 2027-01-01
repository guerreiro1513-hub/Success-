"""Um cenario por perfume. Podio com topo em z=0, camera fixa em -y. Tudo procedural."""
from frascos import *; import random,numpy as np
from cena import cam,setup
def ceu(s,cima,baixo,f=1.,meio=.5):
    w=s.world; n,l=w.node_tree.nodes,w.node_tree.links; tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'],sp.inputs[0]); mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-.15; mr.inputs['From Max'].default_value=meio; l.new(sp.outputs['Z'],mr.inputs[0]); r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*baixo,1); r.color_ramp.elements[1].color=(*cima,1); l.new(mr.outputs[0],r.inputs[0]); l.new(r.outputs[0],n['Background'].inputs[0]); n['Background'].inputs[1].default_value=f
def relevo(m,esc,forca,dist=.05,det=6,vec=None,tipo='ShaderNodeTexNoise'):
    n,l=m.node_tree.nodes,m.node_tree.links; tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=vec or (1,1,1); l.new(tc.outputs['Object'],mp.inputs[0]); t=n.new(tipo); t.inputs['Scale'].default_value=esc; t.inputs['Detail'].default_value=det; l.new(mp.outputs[0],t.inputs['Vector']); b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=forca; b.inputs['Distance'].default_value=dist; l.new(t.outputs[0],b.inputs['Height']); l.new(b.outputs[0],n['Principled BSDF'].inputs['Normal']); return t
def cor2(m,t,c1,c2,a=.35,b=.7):
    n,l=m.node_tree.nodes,m.node_tree.links; r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=a; e[1].position=b; e[0].color=(*c1,1); e[1].color=(*c2,1); l.new(t.outputs[0],r.inputs[0]); l.new(r.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
def podio(m,m2=None,r=2.0,h=.34,aro=None):
    b=.035; lathe('podio',[(0,0),(r-b,0),(r-b*.3,-b*.3),(r,-b),(r,-h)],m,160); r2=r+.55; lathe('podio2',[(r,-h),(r2-b,-h),(r2-b*.3,-h-b*.3),(r2,-h-b),(r2,-h-3)],m2 or m,160)
    if aro: lathe('aro',[(r+.005,-h+.05),(r+.02,-h+.055),(r+.02,-h+.085),(r+.005,-h+.09)],aro,160)
def grade(nm,x0,x1,y0,y1,nx,ny,f,m):
    X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny)); Z=f(X,Y); vs=np.stack([X,Y,Z],-1).reshape(-1,3).tolist(); return add(nm,vs,[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)],m)
def disco(x,y,z,r,col,es,anel=None):
    m=mat('luzdisco',(0,0,0),emit=col,es=es); o=lathe('disco',[(0 if not anel else r-anel,0),(r,0)],m,160); o.rotation_euler=(math.pi/2,0,0); o.location=(x,y,z); return o
def rocha(x,y,z,s,seed,m):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1,location=(x,y,z)); o=bpy.context.object; o.scale=s; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    for st,sz in((.55,.9),(.16,.25)):
        t=bpy.data.textures.new('r%d'%seed,'VORONOI' if st>.3 else 'CLOUDS'); t.noise_scale=sz; d=o.modifiers.new('d','DISPLACE'); d.texture=t; d.strength=st; d.texture_coords='GLOBAL'
    return o
def laranja(fn):
    """textura de fatia de laranja, desenhada por formula"""
    n=900; y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; r=np.hypot(x,y); a=np.arctan2(y,x); k=10; g=np.abs(((a/(2*np.pi)*k)%1)-.5)*2; rg=np.random.default_rng(3); import cv2
    ru=cv2.GaussianBlur(cv2.warpPolar(cv2.GaussianBlur(rg.normal(size=(n,n)).astype(np.float32),(0,0),sigmaX=14,sigmaY=2.2),(n,n),(n/2,n/2),n/2,cv2.WARP_INVERSE_MAP),(0,0),1.2); ru/=ru.std()
    gom=(r<.84)*(r>.09)*np.clip((1-g)*r*14-.55,0,1)*np.clip((.84-r)*40,0,1); c=np.ones((n,n,3))*[.98,.86,.62]; pol=np.stack([.96+.04*ru*.3,.42+.07*ru,.03+.02*ru],-1); c=c*(1-gom[...,None])+pol*gom[...,None]; cs=np.clip((r-.93)*40,0,1)[...,None]; c=c*(1-cs)+np.array([.95,.38,.02])*cs; cv2.imwrite(fn,(np.clip(c[...,::-1],0,1)*255).astype(np.uint8))
def fatia(x,y,z,r,rot,fn,esp=.16):
    m=mat('polpa',rough=.6,sss=.15); m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.3,.12,.03); t=img(m,fn); m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']); ca=mat('casca',(.90,.30,.015),.38,coat=.3); relevo(ca,26,.35,.02)
    N=96; vs=[];uv=[];fs=[]
    for s in(0,1): vs+=[(0,0,s*esp)]; uv+=[(.5,.5)]; vs+=[(r*math.cos(2*math.pi*i/N),r*math.sin(2*math.pi*i/N),s*esp) for i in range(N)]; uv+=[(.5+.5*math.cos(2*math.pi*i/N),.5+.5*math.sin(2*math.pi*i/N)) for i in range(N)]
    fs=[(0,1+(i+1)%N,1+i) for i in range(N)]+[(N+1,N+2+i,N+2+(i+1)%N) for i in range(N)]; o=add('fatia',vs,fs,m,False,uv); vs2=[v for i,v in enumerate(vs) if i not in(0,N+1)]; p=add('casca',vs2,[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)],ca)
    for q in(o,p): q.location=(x,y,z); q.rotation_euler=rot
def c_amber(s):  # noite no mar: agua, rochas e um anel de lua
    ceu(s,(.004,.016,.040),(.03,.115,.19),.8); ag=mat('agua',(.004,.022,.036),.045); relevo(ag,.85,.50,.16,5,(1,1.9,1)); add('agua',[(-60,-20,-.80),(60,-20,-.80),(60,90,-.80),(-60,90,-.80)],[(0,1,2,3)],ag,False)
    pd=mat('pedra',(.028,.033,.040),.24,coat=.6); relevo(pd,3.5,.35,.05,9); podio(pd); rk=mat('rocha',(.022,.028,.034),.38,coat=.5); relevo(rk,4,.6,.08,10)
    for i,(x,y,z,c) in enumerate([(-6.2,9,-1,(3.0,2.2,4.2)),(6.9,12,-1,(3.2,2.4,5.4)),(-10.5,18,-1,(4.2,3,8)),(12,22,-1,(4,3,8.5)),(3.6,2.6,-1,(.75,.6,.75)),(-3.7,2.2,-1.1,(.9,.7,.8))]): rocha(x,y,z,c,i,rk)
    disco(0,26,5.6,5.6,(.50,.80,1),7,.17); disco(0,26.2,5.6,5.4,(.10,.30,.46),.55); area((0,24,6),(0,0,1),7,2600,(.45,.75,1)); area((1.8,-15,1.2),(0,0,1.5),7,200,(1,.90,.78),5)
    return dict(k=(1,.90,.76),r=(.45,.75,1),e=.05,kp=1,f=.3,card=330,lc=13)
def c_dreams(s):  # dunas ao por do sol, madeira e laranja
    ceu(s,(.045,.030,.075),(.62,.17,.07),.75,.40); ar=mat('areia',(.34,.135,.060),.75); relevo(ar,2.2,.35,.10,3,(1,6,1))
    du=lambda X,Y:-1.15+1.5*np.maximum(0,np.sin(X*.16+Y*.10+.6))**1.5*np.clip((Y-3)/9,0,1)*2.0+.9*np.abs(np.sin(X*.11-Y*.17))*np.clip((Y-6)/16,0,1)*1.6; grade('dunas',-45,45,-8,70,360,320,du,ar); disco(.6,66,11.5,9.5,(1,.42,.12),3.0)
    w1=wood('cedro',(.16,.055,.020),(.44,.19,.075),(.5,4,4),.42,coat=.2,bump=.3); podio(w1,w1,aro=mat('latao',(.85,.55,.25),.2,1)); fn='/tmp/claude-0/s/257402216717/scratchpad/k/laranja.png'; laranja(fn)
    fatia(-1.62,-.55,.52,.56,(1.28,.0,.45),fn); fatia(-1.92,-.98,-.335,.52,(.0,0,.3),fn); fatia(1.55,-.80,.46,.48,(1.22,.0,-.55),fn); fatia(1.98,-1.05,-.335,.46,(0,0,1),fn)
    area((2,40,9),(0,0,1),8,4200,(1,.50,.22)); return dict(k=(1,.90,.78),r=(1,.58,.30),e=-.05,kp=1,f=.3)
def c_givenchy(s):  # couro capitone, madeira escura e latao
    ceu(s,(.030,.018,.012),(.05,.028,.016),1); co=mat('couro',(.085,.026,.012),.33,coat=.18); relevo(co,38,.16,.02,3); a=1.45
    def cap(X,Z):
        u=(X/a+Z/(a*1.25)); v=(X/a-Z/(a*1.25)); fu,fv=np.abs(u-np.round(u)),np.abs(v-np.round(v)); d=np.minimum(np.minimum(fu,fv)*3.2,1); bt=np.hypot(fu,fv); return .50*np.sqrt(d+1e-4)*np.clip(bt*3.4,0,1)**.55
    o=grade('capitone',-9,9,-4,10,520,420,cap,co); o.rotation_euler=(math.pi/2,0,0); o.location=(0,7.2,0); lt=mat('latao',(.85,.58,.28),.2,1)
    for i in range(-14,15):
        for j in range(-12,13):
            x,z=(i+j)/2*a,(i-j)/2*a*1.25
            if abs(x)<8 and -3.5<z<9.5: b=lathe('botao',[(0,.11),(.07,.10),(.105,.055),(.115,0)],lt,20); b.rotation_euler=(math.pi/2,0,0); b.location=(x,7.15,z)
    w1=wood('nogueira',(.020,.008,.004),(.12,.048,.020),(.45,4,4),.28,coat=.5,bump=.15); podio(w1,w1,aro=lt); ms=wood('mesa',(.016,.007,.004),(.085,.034,.015),(.25,3,3),.25,coat=.5,bump=.15); add('mesa',[(-20,-12,-.95),(20,-12,-.95),(20,7.2,-.95),(-20,7.2,-.95)],[(0,1,2,3)],ms,False)
    area((-5.5,3.2,9),(-1.5,7.2,3),1.4,620,(1,.62,.32)); area((6,3.5,7),(3,7.2,1),1.2,330,(1,.55,.26)); return dict(k=(1,.90,.78),r=(1,.66,.38),e=.15,kp=1)
def azulejo(fn):
    n=512; y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; r=np.hypot(x,y); a=np.arctan2(y,x); import cv2; est=lambda R,k,f:R/np.cos(((a+f)%(2*np.pi/k))-np.pi/k)*np.cos(np.pi/k)
    st=np.minimum(np.maximum(np.abs(x),np.abs(y)),9); s1=np.maximum(np.abs(x),np.abs(y)); s2=(np.abs(x)+np.abs(y))/2**.5; star=np.minimum(s1,s2); c=np.zeros((n,n,3))+[.030,.13,.17]; L=lambda d,w:np.clip(1.5-np.abs(d)/w,0,1)[...,None]
    c=np.where((star<.62)[...,None],[.72,.60,.42],c); c=np.where((star<.50)[...,None],[.02,.20,.24],c); c=np.where((r<.30+.07*np.cos(8*a))[...,None],[.78,.52,.24],c); c=np.where((r<.13)[...,None],[.45,.09,.05],c); q=np.hypot(np.abs(x)-1,np.abs(y)-1); c=np.where((q<.34)[...,None],[.72,.60,.42],c); c=np.where((q<.25)[...,None],[.45,.09,.05],c); bd=(np.maximum(np.abs(x),np.abs(y))>.975)[...,None]; c=np.where(bd,[.10,.09,.07],c); cv2.imwrite(fn,cv2.GaussianBlur((np.clip(c,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1],(0,0),.8))
def c_ottoman(s):  # palacio: arcos, azulejos e lanternas
    ceu(s,(.05,.05,.06),(.30,.17,.08),.5); fn='/tmp/claude-0/s/257402216717/scratchpad/k/azulejo.png'; azulejo(fn); pd=mat('marmore',(.74,.66,.55),.35); t=relevo(pd,1.4,.05,.02,9); cor2(pd,t,(.50,.41,.31),(.78,.70,.59),.3,.55)
    def azul(nm,rough=.25):
        m=mat(nm,rough=rough,coat=.3); t=img(m,fn); t.extension='REPEAT'; m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']); return m
    az=azul('azulejo'); ou=mat('ouro_a',(.80,.52,.24),.28,1)
    for i,(Y,w) in enumerate(((6,2.75),(12.5,2.75),(19,2.75))):
        zc=3.5; R_=w*1.12; A=math.asin(w/R_); th=[-(math.pi/2-math.acos(w/R_))*0-.47+(math.pi+.94)*k/60 for k in range(61)]; arc=[(R_*math.cos(q),zc+R_*math.sin(q)) for q in th]; x0=arc[0][0]; h=[(x0,-3)]+arc+[(-x0,-3)]; out=[(12,-3)]+[(12*max(-1,min(1,1.5*math.cos(q))),zc+ (12 if 0<q<math.pi else 0)*max(0,min(1,1.5*math.sin(q)))) for q in th]+[(-12,-3)]; n=len(h)
        vs=[(x,Y,z) for x,z in h]+[(x,Y,z) for x,z in out]+[(x,Y+1.1,z) for x,z in h]; add('arco',vs,[(k,k+1,n+k+1,n+k) for k in range(n-1)],az if i!=1 else pd,False,[(v[0]*.62,v[2]*.62) for v in vs]); add('intra',[vs[k] for k in range(n)]+[vs[2*n+k] for k in range(n)],[(k,n+k,n+k+1,k+1) for k in range(n-1)],pd)
        for e,rr in((.0,.10),(.42,.045)): tubo([(x*(1+e/w*.9) ,Y-.06,(z-zc)*(1+e/w*.9)+zc if z>0 else z) for x,z in h],rr,ou)
    add('fundo',[(-14,30,-3),(14,30,-3),(14,30,18),(-14,30,18)],[(0,1,2,3)],mat('luzf',(0,0,0),emit=(1,.60,.28),es=1.6),False); ch=mat('chao',(.34,.25,.17),.10); t=relevo(ch,1.1,.02,.02,8); cor2(ch,t,(.20,.13,.08),(.42,.32,.22)); add('chao',[(-16,-14,-.95),(16,-14,-.95),(16,30,-.95),(-16,30,-.95)],[(0,1,2,3)],ch,False); podio(pd,pd,aro=ou)
    for x,y,z in((-1.9,8.5,5.3),(1.95,10,6.0),(-1.6,15,6.2),(1.7,16,5.3)):
        o=lathe('lanterna',sm([(0,-.55),(.20,-.38),(.34,0),(.20,.38),(0,.55)],6),mat('vidl',(.9,.45,.12),.3,emit=(1,.50,.16),es=7),24); o.location=(x,y,z); tubo([(x,y,z+.5),(x,y,z+8)],.018,ou)
        for q in(-.38,0,.38): g=lathe('ar',[(.20 if q else .345,-.03),(.235 if q else .37,0),(.20 if q else .345,.03)],ou,24); g.location=(x,y,z+q)
    area((-4,2,9),(0,6,2),1.5,420,(1,.72,.42)); area((3.5,9,8),(0,12.5,2),1.5,380,(1,.68,.38)); area((0,22,9),(0,19,2),2,300,(1,.62,.32)); return dict(k=(1,.93,.84),r=(1,.70,.40),e=-.05,kp=.72)
def c_perseus(s):  # templo a noite com a constelacao de Perseu
    ceu(s,(.006,.007,.022),(.060,.034,.085),.8,.55); mb=mat('marmore',(.42,.39,.40),.32); t=relevo(mb,1.2,.06,.03,10); cor2(mb,t,(.16,.14,.155),(.50,.46,.46),.36,.56)
    N=20*6; 
    def coluna(x,y,r=.95,h=13):
        vs=[]; Z=[-1,-.8,0,h*.5,h]; 
        for z in Z:
            q=r*(1-.10*max(0,z)/h)
            for i in range(N): a=2*math.pi*i/N; vs.append((q*(1-.075*abs(math.cos(10*a))**.6)*math.cos(a),q*(1-.075*abs(math.cos(10*a))**.6)*math.sin(a),z))
        o=add('coluna',vs,[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(len(Z)-1) for i in range(N)],mb); o.location=(x,y,0); b=lathe('base',[(r*1.02,-.55),(r*1.18,-.62),(r*1.22,-.75),(r*1.18,-.88),(r*1.30,-.95),(r*1.34,-1.1)],mb,64); b.location=(x,y,0)
    for y in(5,10.5,17,25):
        for x in(-4.1,4.1): coluna(x,y)
    ch=mat('chao',(.07,.06,.075),.09,coat=.3); relevo(ch,.9,.03,.03,8); add('chao',[(-30,-14,-.95),(30,-14,-.95),(30,60,-.95),(-30,60,-.95)],[(0,1,2,3)],ch,False); podio(mb,mb,aro=mat('pratac',(.8,.8,.82),.15,1))
    rg=random.Random(11); es=mat('estrela',(0,0,0),emit=(.80,.88,1),es=9); Y=58; vs=[];fs=[]
    def pt(x,z,r): b=len(vs); vs.extend([(x+r*math.cos(k*math.pi/4),Y,z+r*math.sin(k*math.pi/4)) for k in range(8)]); fs.append(tuple(range(b,b+8)))
    for _ in range(520): pt(rg.uniform(-24,24),rg.uniform(-1,30),.030+.055*rg.random()**4)
    add('estrelas',vs,fs,es,False)
    # Perseu (posicoes relativas reais, AR/Dec -> plano)
    P={'mirfak':(3.405,49.86),'algol':(3.136,40.96),'gama':(3.080,53.51),'delta':(3.715,47.79),'eps':(3.964,40.01),'zeta':(3.902,31.88),'eta':(2.845,55.90),'kapa':(3.158,44.86),'rho':(3.086,38.84),'xi':(3.983,35.79),'tau':(2.904,52.76)}; c=lambda k:(-(P[k][0]-3.42)*15*math.cos(math.radians(45))*.50+.3,(P[k][1]-44)*.42+6.6)
    vs,fs=[],[]
    for k in P: pt(*c(k),.20 if k in('mirfak','algol') else .14)
    e2=mat('perseu',(0,0,0),emit=(1,.90,.75),es=20); add('perseu',vs,fs,e2,False); ln=mat('linha',(0,0,0),emit=(.75,.75,1),es=1.8)
    for a,b in(('eta','gama'),('gama','mirfak'),('mirfak','delta'),('delta','eps'),('eps','xi'),('xi','zeta'),('mirfak','kapa'),('kapa','algol'),('algol','rho')): x0,z0=c(a);x1,z1=c(b); tubo([(x0,Y,z0),(x1,Y,z1)],.035,ln)
    area((-7,2,10),(0,10,2),2,520,(.45,.48,1)); area((6,14,9),(0,16,1),2,450,(.95,.50,.70)); area((0,30,4),(0,0,1),5,900,(.70,.50,1)); return dict(k=(1,.91,.80),r=(.72,.60,1),e=.0,kp=1.15,f=1.1,card=70)
W,H=1500,2080; CAM=((0,-16,4.0),(0,0,1.72),72)
def montar(k,spp=32,esc=1.,vazio=False):
    s=reset(); s=setup(int(W*esc),int(H*esc),spp); s.render.image_settings.color_depth='8'; s.cycles.max_bounces=9; s.cycles.transmission_bounces=9; s.cycles.adaptive_threshold=.05; q=globals()['c_'+k](s); s.view_settings.exposure=q['e']; f=frasco(k) if not vazio else None; p=q['kp']
    L=[area((-4.6,-4.2,4.6),(0,0,1.7),1.3,330*p,q['k'],6),area((4.8,1.6,4.0),(0,0,1.7),.9,420*p,q['r'],6),area((0,-3.5,8.5),(0,0,1),2.6,190*p,q['k']),area((3.4,-9,3.4),(0,0,1.7),1.6,120*p,q['k'],4)]
    if 'card' in q: c=area((0,-8,.5),(0,0,1.4),q.get('lc',6),q['card'],q['k'],3.2); c.visible_camera=False   # rebatedor: o metal da frente reflete isto
    cam(*CAM,q.get('f',.25)); return s,f
if __name__=='__main__':
    import time; k,ang,out,esc,spp=sys.argv[1],float(sys.argv[2]),sys.argv[3],float(sys.argv[4]),int(sys.argv[5]); s,f=montar(k,spp,esc); f.rotation_euler[2]=math.radians(ang); s.render.filepath=out; t=time.time(); bpy.ops.render.render(write_still=True); print('T',k,round(time.time()-t))
