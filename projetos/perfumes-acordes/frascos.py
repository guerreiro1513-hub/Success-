"""Os 5 frascos em 3D, medidos nas fotos do Emilio. 2 unidades = largura do frasco; base em z=0; frente = -y."""
import sys,os,math,bpy; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../vinhos'))
from cena import mat,add,lathe,area,sm,reset,Vector,wood
D=os.path.dirname(os.path.abspath(__file__))+'/source/'
def img(m,fn,data=False,uv=True):
    n=m.node_tree.nodes; t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(fn if '/' in fn else D+fn); t.interpolation='Cubic'; t.extension='EXTEND'
    if data: t.image.colorspace_settings.name='Non-Color'
    return t
def tinta(nm,fn,col,rough=.4,metal=0):
    """material que so' existe onde ha' tinta na foto"""
    m=mat(nm,col,rough,metal); n,l=m.node_tree.nodes,m.node_tree.links; t=img(m,fn,True); l.new(t.outputs[0],n['Principled BSDF'].inputs['Alpha']); return m
def brilha(m,c,e): i=m.node_tree.nodes['Principled BSDF'].inputs; i['Emission Color'].default_value=(*c,1); i['Emission Strength'].default_value=e; return m
def ring(w,d,r,z,k=8):
    o=[]; r=min(r,w/2-1e-3,d/2-1e-3)
    for cx,cy,a in((w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)):
        for i in range(k+1): q=math.radians(a+90*i/k); o.append((cx+r*math.cos(q),cy+r*math.sin(q),z))
    return o
def wn(o): o.modifiers.new('n','WEIGHTED_NORMAL').keep_sharp=True; return o
def prism(nm,rs,m,k=8):
    """rs: aneis (z,w,d,r) de baixo para cima"""
    vs=[];fs=[]; N=4*(k+1)
    for z,w,d,r in rs: vs+=ring(w,d,r,z,k)
    for i in range(len(rs)-1):
        for j in range(N): a=i*N+j; b=i*N+(j+1)%N; fs.append((a,b,b+N,a+N))
    fs+=[tuple(range(N))[::-1],tuple(range((len(rs)-1)*N,len(rs)*N))]; return wn(add(nm,vs,fs,m))
def caixa(nm,w,d,z0,z1,r,m,b=.035):
    q=[(z0,w-2*b,d-2*b,r),(z0+b*.3,w-.6*b,d-.6*b,r),(z0+b,w,d,r),(z1-b,w,d,r),(z1-b*.3,w-.6*b,d-.6*b,r),(z1,w-2*b,d-2*b,r)]; return prism(nm,q,m)
def folha(nm,x0,x1,z0,z1,yf,m,uv,nx=24,nz=24):
    vs=[];u=[];fs=[]
    for j in range(nz+1):
        for i in range(nx+1): x=x0+(x1-x0)*i/nx; z=z0+(z1-z0)*j/nz; vs.append((x,yf(x,z),z)); u.append(uv(x,z))
    for j in range(nz):
        for i in range(nx): a=j*(nx+1)+i; fs.append((a,a+1,a+nx+2,a+nx+1))
    return add(nm,vs,fs,m,True,u)
def vidro(nm='vidro',col=(1,1,1),ior=1.5): return mat(nm,col,0,0,1,ior)
def escovado(nm,col,rough=.33):
    m=mat(nm,col,rough,1); n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(70,70,.9); l.new(tc.outputs['Object'],mp.inputs[0]); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.6; no.inputs['Detail'].default_value=5; l.new(mp.outputs[0],no.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.3; e[1].position=.7; e[0].color=(*[c*.72 for c in col],1); e[1].color=(*[min(1,c*1.22) for c in col],1); l.new(no.outputs['Fac'],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.01; l.new(no.outputs['Fac'],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
def tubo(pts,r,m):
    c=bpy.data.curves.new('tubo','CURVE'); c.dimensions='3D'; c.bevel_depth=r; s=c.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=True
    for p,q in zip(s.points,pts): p.co=(*q,1)
    o=bpy.data.objects.new('tubo',c); bpy.context.scene.collection.objects.link(o); c.materials.append(m); return o
def amber():
    w,d,h=2,1.12,2.52; g=vidro(); br=escovado('bronze',(.50,.365,.235)); os_=[caixa('vidro',w,d,0,h,.07,g)]
    os_.append(caixa('liquido',1.74,.80,.24,2.10,.06,vidro('liq',(1,.90,.66),.907),.05)); os_.append(caixa('ar',1.74,.80,2.115,2.33,.06,vidro('ar',ior=.667),.03))
    # placa: plana, sulco, meia-cana, plana (perfil medido na foto)
    H=h-.08; f=lambda v:0 if v<.648 else (.022 if v<.660 else (-.085*math.sin(math.pi*min(1,(v-.660)/.135))**.8 if v<.795 else 0))
    y=lambda x,z:-d/2-.022+f(1-(z-.04)/H); uv=lambda x,z:((x+.975)/1.95,(z-.04)/H)
    os_.append(folha('placa',-.975,.975,.04,.04+H,y,br,uv,2,260)); sd=os_[-1].modifiers.new('e','SOLIDIFY'); sd.thickness=.02; sd.offset=0
    ink=tinta('tinta_a','m_amber.png',(.012,.010,.009),.45); os_.append(folha('letras',-.975,.975,.04,.04+H,lambda x,z:y(x,z)-.0125,ink,uv,2,260))
    for cx,cz,r,a0,c in((-.975,.04+H,.375,270,(.95,.80,.58)),(.975,.04,.335,90,(.05,.035,.025))):   # arcos gravados nos cantos
        os_.append(tubo([(cx+r*math.cos(math.radians(a0+90*i/16)),-d/2-.033,cz+r*math.sin(math.radians(a0+90*i/16))) for i in range(17)],.009,mat('arco',c,.3,1)))
    os_.append(lathe('gola',[(.30,h-.01),(.30,h+.06)],mat('preto',(.01,.01,.01),.4)))
    c=caixa('tampa',.95,.95,h+.05,h+.98,.02,escovado('bronze2',(.44,.32,.20),.38),.014); k=caixa('corte',.06,1.3,-.5,.5,.005,br,.004); k.rotation_euler=(.42,0,0); k.location=(.48,0,h+.33); k.scale=(1,.03,.5); k.hide_render=True; b=c.modifiers.new('b','BOOLEAN'); b.object=k; b.operation='DIFFERENCE'; os_+=[c,k]
    os_.append(tubo([(0,0,h),(.01,0,1.4),(.05,0,.28)],.03,mat('tubinho',(.95,.95,.92),.2,0,.6,1.1))); return os_
def dreams():
    w,d,h=2,1.02,2.58; g=vidro('vidro',(1,.985,.965)); c=caixa('vidro',w,d,0,h,.07,g); k=caixa('corte',1.10,2,-.3,.13,.01,g,.01); k.hide_render=True; b=c.modifiers.new('b','BOOLEAN'); b.object=k; b.operation='DIFFERENCE'; c.modifiers.move(1,0); os_=[c,k]
    inn=lambda nm,z0,z1,m,fundo:prism(nm,([(z0,1.10,.42,.12),(z0+.05,1.36,.60,.14),(z0+.16,1.50,.68,.12)] if fundo else [(z0,1.5+.26*(z0-.5)/2,.70,.1)])+[(z1,1.5+.26*(z1-.5)/2,.74,.1)],m)
    os_+=[inn('liquido',.46,2.24,vidro('liq',(1,.80,.55),.907),True),inn('ar',2.255,2.52,vidro('ar',ior=.667),False)]
    cr=mat('cromo',(.80,.80,.80),.07,1); os_+=[caixa('chapa',1.99,1.01,h+.004,h+.085,.05,cr,.02),lathe('pescoco',[(.30,h+.08),(.30,h+.27)],cr)]
    z=h+.25; bk=mat('tampa',(.060,.050,.038),.34,.75); os_+=[lathe('tampa',[(.30,z),(.385,z),(.395,z+.015),(.395,z+.70),(.38,z+.73),(.24,z+.73),(.225,z+.71),(.225,z+.69),(0,z+.69)],bk),lathe('disco',[(.205,z+.69),(.205,z+.72),(.195,z+.73),(0,z+.73)],cr)]
    os_.append(folha('letras',-1,1,0,h,lambda x,z:-d/2-.004,brilha(tinta('verm','m_dreams.png',(.80,.022,.014),.45),(1,.03,.02),.35),lambda x,z:((x+1)/2,z/h),1,1))
    os_.append(tubo([(0,0,h),(0,0,2),(.03,0,1.2),(-.10,0,.52)],.033,mat('tubinho',(.97,.95,.90),.2,0,.5,1.1))); return os_
def givenchy():
    w,d,h=2,.95,2.46; g=vidro(); tp=lambda w,d,z0,z1,r,t:[(z0,w-.16,d-.16,r),(z0+.02,w-.07,d-.07,r),(z0+.08,w,d,r),(z1-t,w,d,r),(z1-t*.45,w-.06,d-.05,r),(z1-t*.12,w-.24,d-.18,r),(z1,w-.5,d-.36,r*.8)]
    os_=[prism('vidro',tp(w,d,0,h,.26,.26),g,14)]; iw,id_=1.74,.70
    os_+=[prism('liquido',[(.30,iw-.3,id_-.3,.1),(.34,iw-.10,id_-.1,.16),(.44,iw,id_,.18),(1.98,iw,id_,.18)],vidro('liq',(1,.93,.72),.907),12),prism('ar',[(1.995,iw,id_,.18),(2.14,iw,id_,.18),(2.27,iw-.12,id_-.08,.18),(2.33,iw-.5,id_-.3,.1)],vidro('ar',ior=.667),12)]
    bk=mat('preto',(.006,.006,.006),.09,0,coat=.5); pr=sm([(.28,0),(.44,.02),(.505,.10),(.51,.20),(.46,.29),(.36,.335),(.30,.34)],8); os_.append(lathe('gola',[(r,h-.03+z) for r,z in pr],bk,128))
    z=h+.28; os_.append(lathe('tampa',[(.335,z),(.34,z+.02),(.34,z+.64),(.332,z+.665),(.315,z+.675),(0,z+.675)],bk,128))
    lb=mat('rotulo',rough=.42); n,l=lb.node_tree.nodes,lb.node_tree.links; t=img(lb,'givenchy.png'); gm=n.new('ShaderNodeVectorMath'); gm.operation='MULTIPLY'; gm.inputs[1].default_value=(1.05,1.12,1.3); l.new(t.outputs[0],gm.inputs[0]); l.new(gm.outputs[0],n['Principled BSDF'].inputs['Base Color'])
    os_.append(folha('rotulo',-.705,.705,1.01,1.69,lambda x,z:-d/2-.006,lb,lambda x,z:((x+.705)/1.41,(z-1.01)/.68),1,1))
    os_.append(tubo([(0,0,h),(0,0,2),(.03,0,1.2),(.28,0,.36)],.036,mat('tubinho',(.97,.96,.93),.2,0,.5,1.1))); return os_
def ottoman():
    w,d,h=2,.98,2.42; iv=mat('marfim',(.80,.705,.565),.48,coat=.08); e=-d/2; T=(.16,e-.09,h*.515); F=[(-1,e,0),(.16,e-.09,0),(1,e,0),(1,e,h),(.71,e-.031,h),(-.55,e-.035,h),(-1,e,h),T]; B=[(-x,-y,z) for x,y,z in F]; q=8
    fs=[(0,1,7,5,6),(1,2,3,4,7),(7,4,5)]; fs+=[tuple(i+q for i in f) for f in fs]+[(0,6,3+q,2+q),(2,0+q,6+q,3),(6,5,4,3,6+q,5+q,4+q,3+q),(2,1,0,2+q,1+q,0+q)]
    o=add('corpo',F+B,fs,iv,False); b=o.modifiers.new('b','BEVEL'); b.width=.028; b.segments=4; b.limit_method='ANGLE'; b.angle_limit=math.radians(25); b.harden_normals=True; [setattr(p,'use_smooth',True) for p in o.data.polygons]; os_=[o]
    # painel: desenho em relevo vem da foto (luminancia -> relevo), metal ouro rosado
    gd=mat('ouro',(.80,.50,.30),.22,1); n,l=gd.node_tree.nodes,gd.node_tree.links; t=img(gd,'painel.png',True); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.035; l.new(t.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],n['Principled BSDF'].inputs['Normal'])
    mr=n.new('ShaderNodeValToRGB'); mr.color_ramp.elements[0].color=(.30,.15,.08,1); mr.color_ramp.elements[1].color=(.92,.62,.40,1); mr.color_ramp.elements[1].position=.75; l.new(t.outputs[0],mr.inputs[0]); l.new(mr.outputs[0],n['Principled BSDF'].inputs['Base Color'])
    pl=mat('ouro2',(.92,.64,.36),.16,1); xs=.486; yy=lambda x,z:None
    def P(u,v):  # ponto do painel: u ao longo do topo, v descendo ate' o vertice
        a=Vector((-.55,e-.035,h)).lerp(Vector((.71,e-.031,h)),u); return a.lerp(Vector(T),v)
    for s in(1,-1):
        u1=(xs+.55)/1.26; K=40; vs=[];uv=[];f=[]
        for j in range(K+1):
            for u in(.012,u1): p=P(u,.01+.985*j/K*.985); vs.append((s*p.x,s*(p.y-.006),p.z)); uv.append(((p.x+1)/2,p.z/h))
        f=[(2*j,2*j+1,2*j+3,2*j+2)[::-1] for j in range(K)]; os_.append(add('painel',vs,f,gd,True,uv))
        vs=[];f=[];n_=18
        for i in range(n_+1):
            u=u1+(.988-u1)*i/n_; off=.010+(.022 if i%2 else 0)
            for v in(.01,.985): p=P(u,v); vs.append((s*p.x,s*(p.y-off*(1-.9*v)),p.z))
        f=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n_)]; os_.append(add('pregas',vs,f,pl,False))
    ink=tinta('gravado','m_ottoman.png',(.33,.20,.10),.35,.7); yl=lambda x,z:(e-.09*(x+1)/1.16 if x<=.16 else e-.09*(1-x)/.84)-.003
    os_+=[folha('letras',-.95,.10,.15,.75,yl,ink,lambda x,z:((x+1)/2,z/h),1,1),folha('letras2',.24,.95,.15,.75,yl,ink,lambda x,z:((x+1)/2,z/h),1,1)]
    z0=h-.005; cp=mat('ourotampa',(.90,.62,.36),.10,1); os_.append(lathe('aro',[(.37,z0),(.375,z0+.10),(.36,z0+.13)],cp,128)); N,M=220,200; vs=[];f=[]; H=.86
    gr=[(.10,.05,.3,2),(.18,.07,2.1,1),(.27,.05,1.2,2),(.40,.09,4.2,1),(.52,.06,.4,2),(.62,.08,3.1,1),(.73,.05,5.2,2)]
    for j in range(M+1):
        for i in range(N):
            a=2*math.pi*i/N; z=H*j/M; r=.435-.02*math.exp(-z/.02)-.03*math.exp(-(H-z)/.018)
            for c,A,ph,k in gr: r-=.014*math.exp(-((z-c-A*math.sin(k*a+ph))/.011)**2)
            vs.append((r*math.sin(a),-r*math.cos(a),z0+.12+z))
    f=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(M) for i in range(N)]; os_.append(add('tampa',vs,f,cp)); z=z0+.12+H; os_.append(lathe('topo',[(.405,z),(.26,z),(.25,z-.012),(.24,z),(0,z)],cp,128)); return os_
PW=[(0,.78),(.02,.86),(.06,.915),(.16,.958),(.40,.985),(.75,.998),(1.08,1.0),(1.57,.982),(2.07,.935),(2.33,.885),(2.45,.845),(2.53,.76),(2.72,.40)]
def perseus():
    import numpy as np; zs=np.array([p[0] for p in PW]); ws=np.array([p[1] for p in PW]); from scipy.interpolate import PchipInterpolator as I
    W=I(zs,ws); dp=I([0,.02,.06,.2,1.1,2.1,2.42,2.56,2.72],[.33,.39,.42,.45,.47,.455,.44,.42,.395]); ex=I([0,2.3,2.5,2.72],[3.0,3.0,2.7,2.0]); N=160; Z=np.r_[0,.006,.014,.03,.06,.1,np.linspace(.16,2.4,40),np.linspace(2.42,2.72,24)]; vs=[]
    for z in Z:
        for i in range(N):
            a=2*math.pi*i/N; s,c=math.sin(a),-math.cos(a); k=2/ex(z); vs.append((float(W(z)*math.copysign(abs(s)**k,s)),float(dp(z)*math.copysign(abs(c)**k,c)),float(z)))
    m=len(Z); fs=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(m-1) for i in range(N)]+[tuple(range(N))[::-1]]
    bd=mat('marrom',(.060,.036,.026),.42,.35); os_=[add('corpo',vs,fs,bd)]; yf=lambda x,z:-float(dp(z))*(1-abs(x/float(W(z)))**float(ex(z)))**(1/float(ex(z)))
    Hh=1360/500; uv=lambda x,z:((x+1)/2,z/Hh); os_.append(folha('letras',-.45,.40,.26,.68,lambda x,z:yf(x,z)-.003,tinta('prata_t','m_perseus.png',(.86,.84,.82),.25,1),uv,24,8))
    pr=mat('prata',(.80,.79,.78),.16,1); cz=(1360-516)/500; cx=-.01; y0=yf(0,cz); o=lathe('medalha',[(0,.012),(.30,.012),(.312,.006),(.318,-.02),(.335,-.02),(.35,.014),(.375,.012),(.39,-.03)],bd,96); o.rotation_euler=(math.pi/2,0,0); o.location=(cx,y0+.004,cz); os_.append(o)
    o=lathe('disco',[(0,.016),(.298,.016),(.31,.008)],pr,96); o.rotation_euler=(math.pi/2,0,0); o.location=(cx,y0,cz); os_.append(o)
    os_.append(folha('veado',-.30,.30,cz-.3,cz+.3,lambda x,z:y0-.0185,tinta('preto_m','m_medalha.png',(.02,.015,.012),.4),uv,1,1))
    z0=2.70; cr=mat('cromo',(.86,.855,.85),.09,1); os_.append(lathe('colar',[(.385,z0),(.395,z0+.01),(.395,z0+.17),(.37,z0+.185)],cr,128))
    # tampa em forma de elmo: silhueta tirada da foto
    Le=I([0,.30,.62,.735],[.375,.445,.53,.505]); Re=I([0,.3,.6,.95,1.215],[.375,.415,.45,.44,.385]); top=I([-.53,-.505,-.36,-.14,.08,.23,.37,.42,.46],[.70,.735,.755,.845,.90,1.01,1.195,1.215,1.17]); N=240; M=60; vs=[]
    for j in range(M+1):
        for i in range(N):
            a=2*math.pi*i/N; s,c=math.sin(a),-math.cos(a); t=j/M; zt=float(top(max(-.53,min(.46,s*(.5 if s<0 else .44))))); z=t*zt; r=float(Le(min(z,.735))) if s<0 else float(Re(z)); x=r*math.copysign(abs(s)**.85,s)
            dd=.375+.05*math.sin(math.pi*min(1,z/1.0)); y=dd*math.copysign(abs(c)**.9,c); y+=math.copysign(.045*math.exp(-abs(x+.10)/.10)*min(1,z/.15),c)*(abs(c)>.2); vs.append((x,y,z0+.18+z))
    fs=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(M) for i in range(N)]; b=M*N
    for i in range(1,N//2): fs.append((b+i,b+i+1,b+(N-i-1)%N,b+(N-i)%N)) if i<N//2-1 else None
    fs.append((b,b+1,b+N-1)); o=add('tampa',vs,fs,cr); bv=o.modifiers.new('e','EDGE_SPLIT'); bv.split_angle=math.radians(50); os_.append(o); return os_
TODOS=dict(amber=amber,dreams=dreams,givenchy=givenchy,ottoman=ottoman,perseus=perseus)
def frasco(k):
    p=bpy.data.objects.new('F_'+k,None); bpy.context.scene.collection.objects.link(p)
    for o in TODOS[k]():
        o.parent=p
        if o.name.split('.')[0] in('vidro','liquido','ar','letras','letras2','veado','tubo'): o.visible_shadow=False
    return p
