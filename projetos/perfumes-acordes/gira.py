"""Renderiza so' a area do frasco girando. uso: gira.py <frasco> <pasta> <passo i/n> ; placa.png = quadro inteiro (frente)"""
import sys,os,time; from cenas import *; from bpy_extras.object_utils import world_to_camera_view as wv
NR=66; LENTO=52                                   # quadros girando; a partir de LENTO em resolucao cheia
def ang(i): u=i/(NR-1); return -300*(1-u)**2.6     # termina de frente, freando
if __name__=='__main__':
    k,out,sel=sys.argv[1:4]; os.makedirs(out,exist_ok=True); q=[x for x in(['placa']+list(range(NR)) if sel=='tudo' else [int(x) if x!='placa' else x for x in sel.split(',')]) if not os.path.exists(f'{out}/{x if x=="placa" else "%03d"%x}.png')]
    if len(sys.argv)>4: q=q[::-1]
    if not q: sys.exit()
    s,f=montar(k,16); r=s.render; s.cycles.adaptive_threshold=.10
    for x in q:
        nm=f'{out}/{x if x=="placa" else "%03d"%x}.png'
        if os.path.exists(nm): continue
        t=time.time(); i=NR-1 if x=='placa' else x; f.rotation_euler[2]=math.radians(ang(i)); cheio=x=='placa' or i>=LENTO; r.resolution_percentage=100 if cheio else 60; s.cycles.samples=30 if x=='placa' else 16 if cheio else 14; bpy.context.view_layer.update()
        r.use_border=x!='placa'; r.use_crop_to_border=True
        if x!='placa':
            P=[wv(s,s.camera,M@v.co) for o in f.children if o.type=='MESH' and not o.hide_render for M in(o.matrix_world,f.matrix_world.inverted()@o.matrix_world) for v in o.data.vertices]; X0,X1,Y0,Y1=min(p.x for p in P),max(p.x for p in P),min(p.y for p in P),max(p.y for p in P)
            g=5; X0=math.floor((X0*W-26)/g)*g; X1=math.ceil((X1*W+26)/g)*g; a=math.floor(((1-Y1)*H-14)/g)*g; b=math.ceil(((1-Y0)*H+60)/g)*g; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=(X0+.01)/W,(X1+.01)/W,1-(b-.01)/H,1-(a-.01)/H; open(nm[:-3]+'txt','w').write(f'{X0} {a} {X1} {b}')
        r.filepath=nm[:-4]+f'_tmp{os.getpid()}.png'; bpy.ops.render.render(write_still=True); os.replace(r.filepath,nm); print('Q',k,x,round(time.time()-t,1),flush=True)
