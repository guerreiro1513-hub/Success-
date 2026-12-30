import sys,time,bpy; sys.path.insert(0,__file__.rsplit('/',1)[0]); from adega import *
o,w,h,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
reset(); s=setup(w,h,spp); s.view_settings.exposure=.3; s.cycles.max_bounces=7; s.cycles.transmission_bounces=7
tom=sys.argv[5]; C,Z=montar(tom); luzes()
if tom=='final': cam((0,-11.2,2.1),(0,0,1.75),66,1.2,10.9)
elif tom=='taca': cam((-.35,-6.2,2.0),(.02,0,1.45),74,1.0,6.2)
else: cam((-.4,-10.4,2.2),(.05,0,1.85),70,1.1,10.3)
for i in range(2 if spp<20 else 1):
    t=time.time(); s.render.filepath=o; bpy.ops.render.render(write_still=True); print('TEMPO',round(time.time()-t,1))
