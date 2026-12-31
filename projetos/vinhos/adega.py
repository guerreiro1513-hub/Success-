"""Cenario final: tampo de barril, tunel de barris em abobada, arco com portao de ferro, uvas e amoras."""
import os; from cena import *; from garrafa import garrafa
def brick(nm,uvscale):
    m=mat(nm,rough=.9); n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; u=n.new('ShaderNodeUVMap'); br=n.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=uvscale; br.inputs['Color1'].default_value=(.24,.165,.11,1); br.inputs['Color2'].default_value=(.13,.085,.055,1); br.inputs['Mortar'].default_value=(.05,.037,.027,1); br.inputs['Mortar Size'].default_value=.02
    l.new(u.outputs[0],br.inputs['Vector']); l.new(br.outputs['Color'],b.inputs['Base Color']); return m
def berries(cx,cy,n,seed,col1,col2,rad=(.105,.135),spread=(.85,.50)):
    r=random.Random(seed); m=mat('uva%d'%seed,rough=.30,coat=.25); k,l=m.node_tree.nodes,m.node_tree.links; no=k.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=3; rp=k.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].color=(*col1,1); e[0].position=.38; e[1].color=(*col2,1); e[1].position=.78; l.new(no.outputs['Fac'],rp.inputs[0]); l.new(rp.outputs[0],k['Principled BSDF'].inputs['Base Color'])
    P=[]
    for t in range(30000):
        if len(P)>=n: break
        a=r.uniform(-1,1); wd=spread[1]*(1-.45*abs(a)); q=r.uniform(*rad); p=Vector((cx+a*spread[0],cy+r.uniform(-1,1)*wd,0)); H=max(0,1-((p.y-cy)/wd)**2-.6*a*a)*wd*1.15; p.z=q+r.random()*H
        if all((p-o).length>(q+u)*.93 for o,u in P): P.append((p,q))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=18,radius=1); b=bpy.context.object; b.data.materials.append(m); bpy.ops.object.shade_smooth()
    for i,(p,q) in enumerate(P):
        o=b if i==0 else b.copy()
        if i: bpy.context.scene.collection.objects.link(o)
        o.location=p; o.scale=(q,q,q*r.uniform(1,1.12)); o.rotation_euler=[r.random()*3 for _ in range(3)]
    st=mat('talo%d'%seed,(.10,.075,.03),.7); pts=[(cx+spread[0]*(.2-1.5*t),cy+.05*math.sin(5*t),spread[1]*.95*(1-.5*t)+.05) for t in [i/8 for i in range(9)]]; cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.022; s=cu.splines.new('NURBS'); s.points.add(8); [setattr(s.points[i],'co',(*p,1)) for i,p in enumerate(pts)]; s.use_endpoint_u=True; o=bpy.data.objects.new('talo',cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(st)
def amora(cx,cy,seed):
    r=random.Random(seed); m=bpy.data.materials.get('amora') or mat('amora',(.016,.004,.016),.18,coat=.6); vs=[];fs=[]; s=.115; ax=r.random()*3
    for k in range(-2,4):
        z=k*.045; rr=.10*math.sqrt(max(.05,1-(k-.4)**2/9)); 
        for j in range(8):
            a=(j+.5*(k%2))*math.pi/4; c=Vector((rr*math.cos(a),rr*math.sin(a),z)); b=len(vs); q=.043
            for u in range(5):
                for v in range(8): th=math.pi*u/4; ph=v*math.pi/4; vs.append(tuple(c+Vector((math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th)))*q))
            fs+=[(b+u*8+v,b+u*8+(v+1)%8,b+(u+1)*8+(v+1)%8,b+(u+1)*8+v) for u in range(4) for v in range(8)]
    o=add('amora',vs,fs,m); o.location=(cx,cy,.135); o.rotation_euler=(1.35,0,ax)
def fundo():
    oak=wood('carvalho',(.055,.022,.009),(.24,.115,.045),(2.4,.25,2.4)); oh=wood('tampo',(.10,.045,.018),(.36,.19,.08),(2.6,2.6,.25)); iron=mat('ferro',(.055,.048,.042),.42,.9); ms=(oak,iron,oh)
    # fileiras de barris dos dois lados do tunel (tampos virados para o corredor)
    def fila(xs,sgn,ys,zs):
        for y in ys:
            for z in zs:
                n0=set(bpy.context.scene.collection.objects); barrel(0,0,0,2.75,8,ms); e=bpy.data.objects.new('b',None); bpy.context.scene.collection.objects.link(e)
                for o in set(bpy.context.scene.collection.objects)-n0:
                    if o is not e: o.parent=e
                e.location=(xs,y+(2.9 if z>-2 and z<3 else 0),z); e.rotation_euler=(0,0,sgn*math.pi/2)
    fila(-6.3,1,(8,13.9,19.8,25.7),(-4.6,.4,5.4)); fila(8.6,1,(13,18.9,24.8),(-4.6,.4,5.4))
    # abobada, piso, parede do fundo com arco
    bk=brick('tijolo',1); vs=[];uv=[];fs=[]; N=40; Rv=13
    for y in(-2,38):
        for i in range(N+1): a=math.pi*i/N; vs.append((Rv*1.12*math.cos(a),y,2+Rv*math.sin(a))); uv.append((y*.55,Rv*a*.55))
    fs=[(i,i+1,i+N+2,i+N+1) for i in range(N)]; add('abobada',vs,fs,bk,True,uv)
    for y in(12,21,30): 
        rb=mat('nervura%d'%y,(.20,.15,.105),.85); v=[];f=[]
        for i in range(N+1):
            a=math.pi*i/N
            for q,d in((0,-.6),(0,.6),(.7,-.6),(.7,.6)): v.append(((Rv-q)*1.12*math.cos(a),y+d,2+(Rv-q)*math.sin(a)))
        for i in range(N): b=i*4; f+=[(b+2,b+3,b+7,b+6),(b,b+2,b+6,b+4),(b+1,b+5,b+7,b+3)]
        add('arcoteto',v,f,rb)
    add('piso',[(-20,-5,-8),(20,-5,-8),(20,40,-8),(-20,40,-8)],[(0,1,2,3)],mat('piso',(.07,.05,.035),.38),False)
    ax,aw,ah=1.3,2.5,3.2; Y=31; arc=[(ax+aw*math.cos(math.pi*i/24),ah+aw*math.sin(math.pi*i/24)) for i in range(25)]; hole=[(ax+aw,-8)]+arc+[(ax-aw,-8)]; out=[(20,-8)]+[(ax+18*math.cos(math.pi*i/24),ah+18*math.sin(math.pi*i/24)) for i in range(25)]+[(-20,-8)]
    vs=[(x,Y,z) for x,z in hole]+[(x,Y,z) for x,z in out]+[(x,Y+1.2,z) for x,z in hole]; n=len(hole); fs=[(i,i+1,n+i+1,n+i) for i in range(n-1)]+[(i,2*n+i,2*n+i+1,i+1) for i in range(n-1)]; add('parede',vs,fs,bk,False,[(v[0]*.55,v[2]*.55) for v in vs])
    for i in range(9):
        x=ax-aw+aw*2*(i+.5)/9; h=ah+math.sqrt(max(0,aw*aw-(x-ax)**2)); o=lathe('grade',[(.09,-8),(.09,h)],iron,10); o.location=(x,Y+.5,0)
    for z in(-4,0,3): add('trav',[(ax-aw,Y+.4,z),(ax+aw,Y+.4,z),(ax+aw,Y+.4,z+.25),(ax-aw,Y+.4,z+.25)],[(0,1,2,3)],iron,False)
    add('alem',[(-20,40,-8),(30,40,-8),(30,40,16),(-20,40,16)],[(0,1,2,3)],mat('alem',(.35,.22,.12),.9),False)
    area((ax,33,6),(ax,40,0),4,650,(1,.60,.28)); area((1.6,8,7),(-3,13,1.5),2.2,520,(1,.60,.30)); area((1.2,18,9),(-3,22,1),2.5,620,(1,.58,.28)); area((0,14,8),(5,19,1),2.2,480,(1,.58,.28)); area((1,26,3),(1.3,31,9),2,160,(1,.55,.26))
    for i,(x,y,z) in enumerate([(-1.9,13.5,8.4),(-1.9,24,8.2),(4.2,21.5,8.2),(-1.9,30,6.4),(4.5,30,6.4)]):
        o=lathe('lampada',sm([(0,0),(.16,.12),(.17,.34),(0,.55)],4),mat('lamp%d'%i,emit=(1,.55,.2),es=16),16); o.location=(x,y,z)
def tampo():
    w=wood('tampo_mesa',(.030,.012,.005),(.19,.085,.034),(.30,3.0,3.0),.34,coat=.22,bump=.45); Rt=4.3; n=9; cy=.4
    for i in range(n):
        a,b=-Rt+2*Rt*i/n+.014,-Rt+2*Rt*(i+1)/n-.014; e=.035; top=[];K=16
        def sl(y,inset=0): 
            x=math.sqrt(max(0,(Rt)**2-y*y))-inset; return x
        ys=[a,a+e]+[a+e+(b-a-2*e)*q/K for q in range(1,K)]+[b-e,b]; vs=[];
        for y in ys: z=0 if a+e-1e-6<=y<=b-e+1e-6 else -e; x=sl(y); vs+=[(-x,y+cy,z),(x,y+cy,z)]
        vs+=[(-sl(a),a+cy,-.5),(sl(a),a+cy,-.5)]; m=len(ys); fs=[(2*j,2*j+1,2*j+3,2*j+2) for j in range(m-1)]+[(2*m,2*m+1,1,0)]
        o=add('prancha',vs,fs,w,False); o.location=(R.uniform(-.02,.02),0,0)
    st=wood('borda',(.035,.014,.006),(.17,.075,.03),(3,3,.35),.4,coat=.15); N=44; 
    for i in range(N):
        a0,a1=[2*math.pi*(i+q)/N for q in(.012,.988)]; vs=[];
        for a in(a0,(a0+a1)/2,a1):
            for r,z in((Rt-.02,-.4),(Rt-.02,.12),(Rt+.03,.16),(Rt+.24,.16),(Rt+.30,.11),(Rt+.62,-6)): vs.append((r*math.cos(a),r*math.sin(a)+cy,z))
        o=add('aduela',vs,[(k*6+j,k*6+j+1,k*6+j+7,k*6+j+6) for k in range(2) for j in range(5)],st,False)
    iron=mat('ferro_m',(.075,.065,.055),.36,.95)
    for z,w_ in((-.62,.36),(-2.6,.36)): r=Rt+.30-(z)*.055; o=lathe('aro',[(r+.01,z-w_),(r+.06,z-w_),(r+.04,z+w_),(r-.01,z+w_)],iron,128); o.location=(0,cy,0)
def montar(tomada):
    """monta a cena; devolve (catena, zapata)"""
    fundo(); tampo()
    C=garrafa(D+'/source/catena.png',(29,393,225,720),187,'catena',(.115,.062,.030),tex=D+'/rotulo_catena_hd.png'); Z=garrafa(D+'/source/zapata.png',(5,322,180,449),141,'zapata',(.30,.012,.014),tex=D+f"/rotulo_{os.environ.get('ZAPATA','zapata')}_hd.png")
    zm=bpy.data.materials['capsula_zapata'].node_tree.nodes['Principled BSDF'].inputs; zm['Metallic'].default_value=.25; zm['Roughness'].default_value=.36
    red=((.050,.006,.016),(.20,.055,.085)); blk=((.012,.004,.018),(.075,.045,.095))
    far=lambda o:[setattr(c,'hide_render',True) for c in o.children]
    if tomada=='catena': far(Z); C.location=(0,0,0); berries(-1.18,.15,46,3,*red); berries(1.35,.55,40,5,*blk); [amora(x,y,i) for i,(x,y) in enumerate([(.62,-.62),(.92,-.48),(.80,-.85),(-.55,-.80)])]
    elif tomada=='zapata': far(C); Z.location=(0,0,0); goblet(1.12,.55,.96); berries(-1.22,.20,50,11,*blk); [amora(x,y,i+9) for i,(x,y) in enumerate([(-.42,-.72),(-.75,-.90),(.62,-.55)])]
    elif tomada=='taca': C.location=(-.86,3.0,0); Z.location=(.90,3.2,0); goblet(0,0,1.0,.46); berries(-1.05,.35,40,3,*red,spread=(.6,.42)); berries(1.1,.55,36,5,*blk,spread=(.6,.42)); amora(.62,-.42,3); amora(-.45,-.55,4)
    else: C.location=(-.62,.25,0); Z.location=(.62,.25,0); berries(-1.55,-.1,40,3,*red,spread=(.55,.45)); berries(1.55,-.05,40,5,*blk,spread=(.55,.45)); [amora(x,y,i+20) for i,(x,y) in enumerate([(-.12,-.62),(.16,-.50),(.06,-.85),(-.80,-.90),(.95,-.85)])]
    candle(-2.9,3.1,1.0,.26); candle(2.75,3.3,1.5,.26); return C,Z
def luzes():
    L={}
    L['esq']=area((-5.2,-3.0,4.6),(0,0,1.6),1.2,300,(1,.86,.70),6); L['dir']=area((4.9,2.0,3.6),(0,0,1.5),.6,260,(1,.70,.42),5.5)
    L['cima']=area((0,4.6,7.5),(0,0,1),2.4,170,(1,.74,.48)); L['frente']=area((-2.6,-10,4.6),(0,0,1.2),2.2,150,(1,.88,.74)); return L
