"""Planos do filme. uso: python filme.py <pasta> <larg> <alt> <spp> <plano|quadro,...>
Renderiza quadros-chave a cada PASSO quadros; intermedia.py calcula os do meio."""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
FPS=30; PASSO=6
# nome: (cenario, inicio, fim, camera A -> B (pos, alvo), lente, diafragma)
PL={'p1':('taca',0,96,((-.75,-7.4,2.35),(.0,0,1.62)),((-.1,-6.1,1.95),(.02,0,1.50)),72,1.0),
 'p2':('catena',96,186,((-1.5,-4.7,3.05),(-.02,0,2.62)),((-.75,-4.6,1.55),(0,-.2,1.22)),80,1.6),
 'p3':('catena',186,282,((.9,-9.3,2.05),(.03,0,1.95)),((-.3,-10.4,2.2),(.04,0,1.98)),70,1.1),
 'p4':('zapata',282,366,((.80,-4.95,1.95),(.03,-.1,1.72)),((.25,-4.5,1.55),(0,-.2,1.36)),80,1.6),
 'p5':('zapata',366,462,((-1.0,-9.4,2.0),(.12,0,1.95)),((.15,-10.4,2.2),(.10,0,1.98)),70,1.1),
 'p6':('final',462,600,((-.55,-10.2,2.0),(0,0,1.92)),((.12,-11.4,2.2),(0,0,1.95)),66,1.2)}
def quadros(p): a,b=PL[p][1:3]; return sorted(set(list(range(a,b,3 if p=='p1' else PASSO))+[b-1]))  # taca de perto: vidro pede o dobro
def suave(u): return u*u*(3-2*u)
def camera(p,x):
    """posicao e alvo da camera no quadro x"""
    a,b,A,B=PL[p][1:5]; u=(x-a)/(b-1-a); v=.35*u+.65*suave(u); return tuple([m+(n-m)*v for m,n in zip(A[i],B[i])] for i in(0,1))
if __name__=='__main__':
    from adega import *
    out,w,h,spp,sel=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; REG=sys.argv[6] if len(sys.argv)>6 else None; os.makedirs(out,exist_ok=True)
    p,_,q=sel.partition('|'); cen,a,b,A,B,lente,f=PL[p]; qs=[int(x) for x in q.split(',')] if q else quadros(p); qs=[x for x in qs if not os.path.exists(f'{out}/{x:04d}.png')]
    if not qs: sys.exit()
    reset(); s=setup(w,h,spp); s.view_settings.exposure=.3; s.cycles.max_bounces=7; s.cycles.transmission_bounces=7; s.cycles.adaptive_threshold=.04; s.render.image_settings.color_depth='8'
    montar(cen); L=luzes(); L['frente'].visible_glossy=False; L['frente'].data.energy=210
    E={k:o.data.energy for k,o in L.items()}; amb=[o for o in bpy.data.objects if o.type=='LIGHT' and o not in L.values()]; EA=[o.data.energy for o in amb]; x0=L['esq'].location.x
    c=cam(A[0],A[1],lente,f)
    for x in qs:
        if os.path.exists(f'{out}/{x:04d}.png'): continue
        t0=time.time(); u=(x-a)/(b-1-a); v=.35*u+.65*suave(u); pos=Vector(A[0]).lerp(Vector(B[0]),v); tg=Vector(A[1]).lerp(Vector(B[1]),v)
        c.location=pos; c.rotation_euler=(tg-pos).to_track_quat('-Z','Y').to_euler(); c.data.dof.focus_distance=(Vector((0,-.35,tg.z))-pos).length if cen!='taca' else (Vector((0,-.3,tg.z))-pos).length
        # luz: abertura sai do escuro; nos demais a faixa de luz corre pelo vidro
        g=1.0; d=1.0
        if p=='p1': g=suave(min(1,max(0,(u-.12)/.6))); d=.10+.90*suave(min(1,u/.75))
        L['esq'].location.x=x0+(u-.5)*3.0; L['esq'].rotation_euler=(Vector((0,0,1.6))-L['esq'].location).to_track_quat('-Z','Y').to_euler()
        for k in L: L[k].data.energy=E[k]*(g if k in('frente','esq') else max(.35,g) if k=='dir' else g)
        for o,e in zip(amb,EA): o.data.energy=e*d
        if REG:  # so' a area dos rotulos; o resto vem do quadro ja' pronto em REG
            from bpy_extras.object_utils import world_to_camera_view as wv
            bpy.context.view_layer.update(); pts=[wv(s,c,o.matrix_world@v.co) for o in bpy.data.objects if o.name.startswith(('rotulo','corpo','capsula') if cen!='catena' else 'rotulo') and not o.hide_render for v in o.data.vertices]
            mg=.02; r=s.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x=max(0,min(q.x for q in pts)-mg*1.8); r.border_max_x=min(1,max(q.x for q in pts)+mg*1.8); r.border_min_y=max(0,min(q.y for q in pts)-mg); r.border_max_y=min(1,max(q.y for q in pts)+mg)
        s.render.filepath=f'{out}/.tmp{x:04d}.png'; bpy.ops.render.render(write_still=True)
        if REG:
            import cv2,numpy as np; n=cv2.imread(s.render.filepath); v=cv2.imread(f'{REG}/{x:04d}.png').astype(np.float32); m=np.zeros((h,w),np.float32); X0,X1,Y0,Y1=int(r.border_min_x*w),int(r.border_max_x*w),int((1-r.border_max_y)*h),int((1-r.border_min_y)*h)
            q=10; m[(Y0+q if Y0>0 else 0):(Y1-q if Y1<h else h),(X0+q if X0>0 else 0):(X1-q if X1<w else w)]=1; m=cv2.blur(cv2.copyMakeBorder(m,20,20,20,20,cv2.BORDER_REPLICATE),(13,13))[20:-20,20:-20,None]; cv2.imwrite(s.render.filepath,np.clip(n[...,:3]*m+v*(1-m),0,255).astype(np.uint8))
        os.replace(s.render.filepath,f'{out}/{x:04d}.png'); print('Q',x,round(time.time()-t0,1),flush=True)
