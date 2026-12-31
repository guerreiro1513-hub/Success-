"""Mapa de posicao 3D (mundo) de cada pixel, para todos os quadros. uso: posicao.py <pasta> <plano|quadros>"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from filme import *; from adega import *
out,sel=sys.argv[1:3]; os.makedirs(out,exist_ok=True); p,_,q=sel.partition('|'); cen,a,b,A,B,lente,f=PL[p]
nome=lambda x:f'{x:04d}' if isinstance(x,int) else f'{x:08.3f}'
if q=='filme': from montagem import cena,TL; L=[cena(p,k) for k in range(*TL[p][:2])]+quadros(p)   # so' os quadros que o filme usa
else: L=[int(z) for z in q.split(',')] if q else range(a,b)
qs=[x for x in dict.fromkeys(L) if not os.path.exists(f'{out}/{nome(x)}.exr')]
if not qs: sys.exit()
reset(); s=setup(1080,1920,1); montar(cen); c=cam(A[0],A[1],lente,f); c.data.dof.use_dof=False
for o in list(bpy.data.objects):
    if o.type=='LIGHT': bpy.data.objects.remove(o)
m=bpy.data.materials.new('pos'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; n.clear(); g=n.new('ShaderNodeNewGeometry'); ad=n.new('ShaderNodeVectorMath'); ad.inputs[1].default_value=(100,100,100); e=n.new('ShaderNodeEmission'); o=n.new('ShaderNodeOutputMaterial'); l.new(g.outputs['Position'],ad.inputs[0]); l.new(ad.outputs[0],e.inputs[0]); l.new(e.outputs[0],o.inputs[0])
bpy.context.view_layer.material_override=m; y=s.cycles; y.use_denoising=False; y.use_adaptive_sampling=False; y.max_bounces=0; y.sample_clamp_indirect=0; y.sample_clamp_direct=0; y.pixel_filter_type='BOX'; y.filter_width=.01; s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; s.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
i=s.render.image_settings; i.file_format='OPEN_EXR'; i.color_mode='RGB'; i.color_depth='32'; i.exr_codec='ZIP'; s.render.threads_mode='FIXED'; s.render.threads=2
for x in qs:
    t=time.time(); P,T=camera(p,x); c.location=P; c.rotation_euler=(Vector(T)-Vector(P)).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'{out}/tmp{nome(x)}.exr'; bpy.ops.render.render(write_still=True); os.replace(s.render.filepath,f'{out}/{nome(x)}.exr'); print('P',x,round(time.time()-t,2),flush=True)
