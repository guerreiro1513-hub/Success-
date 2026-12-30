"""Adega em 3D (Blender/Cycles). Tudo procedural; so' os rotulos vem de foto. 1 unidade = 10 cm, mesa em z=0."""
import bpy,math,random,os
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__)); R=random.Random(7)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
def mat(nm,col=(.8,.8,.8),rough=.5,metal=0,trans=0,ior=1.5,emit=None,es=0,coat=0,sss=0):
    m=bpy.data.materials.new(nm); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; i=b.inputs
    i['Base Color'].default_value=(*col,1); i['Roughness'].default_value=rough; i['Metallic'].default_value=metal; i['Transmission Weight'].default_value=trans; i['IOR'].default_value=ior; i['Coat Weight'].default_value=coat; i['Subsurface Weight'].default_value=sss
    if emit: i['Emission Color'].default_value=(*emit,1); i['Emission Strength'].default_value=es
    return m
def wood(nm,c1,c2,scale=(1,1,1),rough=.45,plank=None,coat=0,bump=.25):
    m=mat(nm,rough=rough,coat=coat); n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale; l.new(tc.outputs['Object'],mp.inputs[0])
    no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=9; no.inputs['Roughness'].default_value=.62; no.inputs['Distortion'].default_value=.7; l.new(mp.outputs[0],no.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[0].color=(*c1,1); r.color_ramp.elements[1].position=.72; r.color_ramp.elements[1].color=(*c2,1); l.new(no.outputs['Fac'],r.inputs[0]); out=r.outputs[0]
    oi=n.new('ShaderNodeObjectInfo'); mr=n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.62; mr.inputs['To Max'].default_value=1.2; l.new(oi.outputs['Random'],mr.inputs[0]); mx=n.new('ShaderNodeVectorMath'); mx.operation='SCALE'; l.new(out,mx.inputs[0]); l.new(mr.outputs[0],mx.inputs['Scale']); l.new(mx.outputs[0],b.inputs['Base Color'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.03; l.new(no.outputs['Fac'],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    rr=n.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value=rough+.12; rr.inputs['To Max'].default_value=rough-.12; l.new(no.outputs['Fac'],rr.inputs[0]); l.new(rr.outputs[0],b.inputs['Roughness']); return m
def add(nm,vs,fs,m,smooth=True,uv=None,col=None):
    me=bpy.data.meshes.new(nm); me.from_pydata(vs,[],fs); me.update(); o=bpy.data.objects.new(nm,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth=smooth
    if uv:
        u=me.uv_layers.new(name='UV')
        for lp in me.loops: u.data[lp.index].uv=uv[lp.vertex_index]
    return o
def lathe(nm,prof,m,seg=96,smooth=True,close=False):
    """prof: lista (raio,z); com close o perfil fecha nele mesmo"""
    vs=[(r*math.sin(2*math.pi*j/seg),-r*math.cos(2*math.pi*j/seg),z) for r,z in prof for j in range(seg)]; k=len(prof); fs=[]
    for i in range(k if close else k-1):
        for j in range(seg): a,b=i*seg+j,i*seg+(j+1)%seg; c,d=((i+1)%k)*seg+(j+1)%seg,((i+1)%k)*seg+j; fs.append((a,b,c,d))
    return add(nm,vs,fs,m,smooth)
def sm(pts,n=6):
    """suaviza o perfil (Catmull-Rom)"""
    o=[]
    for i in range(len(pts)-1):
        p=[pts[max(i-1,0)],pts[i],pts[i+1],pts[min(i+2,len(pts)-1)]]
        for s in range(n):
            t=s/n; o.append(tuple(max(0,.5*(2*p[1][q]+(p[2][q]-p[0][q])*t+(2*p[0][q]-5*p[1][q]+4*p[2][q]-p[3][q])*t*t+(3*p[1][q]-p[0][q]-3*p[2][q]+p[3][q])*t**3)) for q in(0,1)))
    return o+[pts[-1]]
def area(loc,tgt,size,pw,col,sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=pw; l.color=col; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('luz',l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def barrel(x,y,z,rad,ln,ms):
    st,hoop,head=ms; N=26
    for i in range(N):   # aduelas
        vs=[];fs=[];K=9;g=.012
        for k in range(K+1):
            t=k/K*2-1; r=rad*(1-.13*t*t)
            for a in((i+g)/N,(i+1-g)/N,(i+.5)/N): 
                q=a*2*math.pi; rr=r*(1.004 if a==(i+.5)/N else 1); vs.append((rr*math.cos(q),t*ln/2,rr*math.sin(q)))
        for k in range(K): a=k*3; fs+=[(a,a+2,a+5,a+3),(a+2,a+1,a+4,a+5)]
        o=add('aduela',vs,fs,st); o.location=(x,y,z)
    for t in(-.93,-.70,-.32,.32,.70,.93):
        r=rad*(1-.13*t*t)+.03; w=.16; o=lathe('aro',[(r-.05,-w),(r,-w),(r+.012,0),(r,w),(r-.05,w)],hoop,64); o.rotation_euler=(math.pi/2,0,0); o.location=(x,y+t*ln/2,z)
    for s in(-1,1):      # tampo
        r=rad*.86; n=7
        for i in range(n):
            a,b=-r+2*r*i/n+.012,-r+2*r*(i+1)/n-.012; pts=[]
            for q in range(9): xx=a+(b-a)*q/8; pts.append((xx,s*ln*.475,math.sqrt(max(0,r*r-xx*xx))))
            pts+=[(p[0],p[1],-p[2]) for p in pts[::-1]]; o=add('tampo',pts,[tuple(range(len(pts)))],head,False); o.location=(x,y,z)
def scene_base():
    s=bpy.context.scene
    oak=wood('carvalho',(.055,.022,.009),(.24,.115,.045),(2.4,.25,2.4)); oh=wood('tampo',(.09,.04,.016),(.34,.18,.075),(2.6,2.6,.25)); iron=mat('ferro',(.055,.048,.042),.42,.9)
    ms=(oak,iron,oh)
    for i,x in enumerate((-9.6,-3.2,3.2,9.6)): barrel(x,16+R.uniform(-.3,.3),.2,3.05,9,ms)
    for x in(-6.4,0,6.4): barrel(x,16.4+R.uniform(-.3,.3),5.75,3.05,9,ms)
    # parede de pedra e arco
    st=mat('pedra',(.16,.12,.09),.9); n,l=st.node_tree.nodes,st.node_tree.links; b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); br=n.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=.42; br.inputs['Color1'].default_value=(.20,.145,.10,1); br.inputs['Color2'].default_value=(.10,.07,.05,1); br.inputs['Mortar'].default_value=(.03,.022,.016,1); br.inputs['Mortar Size'].default_value=.03
    mp=n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.pi/2,0,0); l.new(tc.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],br.inputs['Vector']); l.new(br.outputs['Color'],b.inputs['Base Color'])
    add('parede',[(-40,24,-12),(40,24,-12),(40,24,30),(-40,24,30)],[(0,1,2,3)],st,False)
    # mesa: pranchas
    top=wood('mesa',(.022,.009,.004),(.125,.052,.020),(.22,3.2,3.2),.30,coat=.35,bump=.35)
    for i in range(9):
        y0=-7+i*1.55; x0=-14; vs=[]; g=.018; b_=.05; h=.6
        pr=[(y0+g,-h),(y0+g,-b_),(y0+g+b_,0),(y0+1.55-g-b_,0),(y0+1.55-g,-b_),(y0+1.55-g,-h)]
        for x in(-14,14): vs+=[(x,y,z) for y,z in pr]
        o=add('prancha',vs,[(j,j+6,j+7,j+1) for j in range(5)],top,False); o.location=(R.uniform(-.1,.1),0,0)
    return s
def glassmat(nm,col,rough=0,shadow=.75,ior=1.5):
    """vidro com sombra translucida (sem caustica, sem ruido)"""
    m=mat(nm,col,rough,0,1,ior); n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; o=n['Material Output']; t=n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*[c**.5*shadow for c in col],1); lp=n.new('ShaderNodeLightPath'); mx=n.new('ShaderNodeMixShader'); l.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]); l.new(b.outputs[0],mx.inputs[1]); l.new(t.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0]); return m
def goblet(x,y,sc=1,fill=.42):
    g=glassmat('cristal',(1,1,1)); out=sm([(.0,.02),(.33,.03),(.36,.05),(.20,.09),(.05,.17),(.036,.35),(.036,.85),(.06,1.0),(.25,1.14),(.42,1.38),(.455,1.62),(.41,1.95),(.355,2.22)],7); inn=sm([(.347,2.22),(.402,1.95),(.446,1.62),(.411,1.38),(.24,1.155),(.0,1.075)],7)
    o=lathe('taca',out+[(.351,2.226)]+inn,g,96); lv=1.075+(1.62-1.075)*fill/.42*1.0
    win=[p for p in inn[::-1] if p[1]<lv]; rl=win[-1][0]; w=lathe('vinho',[(max(r-.0015,0),z+.0015) for r,z in win]+[(rl-.002,lv+.012),(rl-.02,lv),(0,lv)],glassmat('vinho',(.22,.002,.012),0,.35,1.34),96)
    for q in(o,w): q.location=(x,y,0); q.scale=(sc,)*3
    return o,w
def grapes(cx,cy,n=58,seed=3):
    r=random.Random(seed); m=mat('uva',(.028,.006,.030),.33,coat=.25,sss=.0); n_,l=m.node_tree.nodes,m.node_tree.links; no=n_.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=4; rp=n_.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color=(.018,.003,.020,1); rp.color_ramp.elements[0].position=.4; rp.color_ramp.elements[1].color=(.085,.050,.105,1); rp.color_ramp.elements[1].position=.75; l.new(no.outputs['Fac'],rp.inputs[0]); l.new(rp.outputs[0],n_['Principled BSDF'].inputs['Base Color'])
    P=[]; t=0
    while len(P)<n and t<20000:
        t+=1; a=r.uniform(-1,1); wd=.50*(1-.45*a); p=Vector((cx+a*.85,cy+r.gauss(0,.42)*wd*1.5,0)); q=r.uniform(.105,.135); p.z=q+max(0,r.random()**1.6*wd*1.1)
        if abs(p.y-cy)<wd and all((p-o).length>(q+u)*.90 for o,u in P): P.append((p,q))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=18,radius=1); b=bpy.context.object; b.data.materials.append(m); bpy.ops.object.shade_smooth()
    for i,(p,q) in enumerate(P): o=b if i==0 else b.copy(); (i and bpy.context.scene.collection.objects.link(o)); o.location=p; o.scale=(q,q,q*r.uniform(1,1.12)); o.rotation_euler=(r.random()*3,r.random()*3,r.random()*3)
def candle(x,y,h,r=.32):
    w=mat('cera',(.80,.62,.40),.5,emit=(1,.38,.10),es=.35); lathe('vela',[(0,0),(r,0),(r,h-.04),(r-.05,h),(r-.12,h-.05),(0,h-.07)],w,40).location=(x,y,0)
    f=mat('chama',emit=(1,.50,.16),es=42); o=lathe('chama',sm([(0,0),(.055,.07),(.065,.16),(.03,.32),(0,.44)],4),f,20); o.location=(x,y,h+.03)
    l=bpy.data.lights.new('v','POINT'); l.energy=26; l.color=(1,.50,.2); l.shadow_soft_size=.12; q=bpy.data.objects.new('luzvela',l); bpy.context.scene.collection.objects.link(q); q.location=(x,y,h+.28); return o,q
def lights():
    area((-5.5,-3.5,5.5),(0,0,1.6),1.3,300,(1,.82,.62),5.5)   # faixa de luz esquerda (reflexo longo no vidro)
    area((5.2,1.5,3.6),(0,0,1.5),.7,230,(1,.66,.38),5)          # contraluz direita
    area((0,5.5,8),(0,0,1),3,160,(1,.70,.42))                   # luz de topo por tras
    for x in(-8,0,8): area((x,10,11.5),(x,16,3),2,520,(1,.55,.24)) # barris
def cam(loc,tgt,lens=70,f=1.4,foc=None):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('cam',c); s=bpy.context.scene; s.collection.objects.link(o); s.camera=o; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=lens; c.clip_end=200; o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=foc or (Vector(tgt)-Vector(loc)).length; return o
def setup(w,h,spp):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=10; c.transmission_bounces=10; c.transparent_max_bounces=12; c.diffuse_bounces=2; c.glossy_bounces=4; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=4; c.blur_glossy=.6
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.render.use_persistent_data=True; s.render.image_settings.file_format='PNG'; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=0
    s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[0].default_value=(.010,.006,.004,1); return s
