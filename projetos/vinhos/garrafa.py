"""Garrafa a partir da foto: perfil da silhueta (solido de revolucao) + rotulo real projetado na frente."""
import numpy as np,math,bpy
from PIL import Image
from scipy.ndimage import gaussian_filter1d as gf
from cena import *
def perfil(png,H=3.05):
    a=np.array(Image.open(png).convert('RGBA')); al=a[...,3]>128; r=np.where(al.any(1))[0]; L=al.argmax(1)[r]; Rr=al.shape[1]-1-al[:,::-1].argmax(1)[r]; hw=(Rr-L+1)/2; cx=np.median((Rr+L)/2); k=H/len(r); return a,r,hw,cx,k
def garrafa(png,box,cap_y,nome,capcol,rot=0,tex=None):
    """box=(x0,y0,x1,y1) do rotulo na foto; cap_y=fim da capsula (px)"""
    a,r,hw,cx,k=perfil(png); base=r[-1];
    if nome=='zapata':   # recorte falhou junto ao rotulo (degrau): corpo reto entre ombro e base, medido na propria foto
        w=(r>r[0]+300)&(r<base-30); q=np.where(w&(hw>np.percentile(hw[w],40)))[0]; f=np.polyfit(r[q],hw[q],1); ideal=np.polyval(f,r); hw=np.where(w,ideal,hw); print('corpo zapata',ideal[w][[0,-1]].round(1))
    hs=np.r_[gf(hw,2.2)]; z=(base-r)*k; pr=[(float(h*k),float(q)) for h,q in zip(hs,z)][::-1]
    RB=float((np.max if nome=='zapata' else np.median)(hw[(r>box[1])&(r<box[3])])*k); zc=(base-cap_y)*k
    body=[(0,0),(RB*.80,0),(RB*.93,.015),(RB*.985,.05)]+[p for p in pr if .09<p[1]<zc+.02][::5]; body+=[(body[-1][0]*.96,zc+.02)]
    g=mat('vidro_'+nome,(.004,.006,.004),.035,coat=1); g.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.6
    p=bpy.data.objects.new('G_'+nome,None); bpy.context.scene.collection.objects.link(p)
    top=[q for q in pr if q[1]>=zc]; cp=[(top[0][0]*.97,zc)]+[(q[0]+.004,q[1]) for q in top[:-3:2]]+[(top[-4][0]*.9,top[-1][1]),(0,top[-1][1])]
    os_=[lathe('corpo',body,g,160),lathe('capsula',cp,mat('capsula_'+nome,capcol,.34,.75),128)]
    x0,y0,x1,y1=box; fn=tex or D+f'/rotulo_{nome}.png'
    if not tex: im=Image.open(png).convert('RGB').crop(box); im.resize((im.width*6,im.height*6),Image.LANCZOS).save(fn)
    A,B=(x0-cx)*k/RB,(x1-cx)*k/RB; ta,tb=math.asin(max(A,-.985)),math.asin(min(B,.985)); N,M=64,24; vs=[];uv=[];fs=[]
    import json; json.dump(dict(R=RB+.005,A=A,B=B,z1=(base-y0)*k,z0=(base-y1)*k),open(D+f'/geo_{nome}.json','w'))
    for j in range(M+1):
        zz=(base-(y0+(y1-y0)*j/M))*k
        for i in range(N+1): t=ta+(tb-ta)*i/N; q=RB+.005; vs.append((q*math.sin(t),-q*math.cos(t),zz)); uv.append(((math.sin(t)-A)/(B-A),1-j/M))
    for j in range(M):
        for i in range(N): s=j*(N+1)+i; fs.append((s,s+N+1,s+N+2,s+1))
    pm=mat('papel_'+nome,rough=.62); n,l=pm.node_tree.nodes,pm.node_tree.links; t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(fn); t.interpolation='Cubic'; l.new(t.outputs[0],n['Principled BSDF'].inputs['Base Color']); os_.append(add('rotulo',vs,fs,pm,True,uv))
    for o in os_: o.parent=p
    p.rotation_euler[2]=rot; return p
