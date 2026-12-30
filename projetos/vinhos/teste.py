import sys,time,bpy; sys.path.insert(0,__file__.rsplit('/',1)[0]); from cena import *; from garrafa import garrafa
reset(); setup(720,1280,40); scene_base(); lights(); bpy.context.scene.view_settings.exposure=.35
garrafa(D+'/source/catena.png',(29,393,225,720),187,'catena',(.115,.062,.030),0)
area((-3.2,-9,3.4),(0,0,1.3),1.6,95,(1,.86,.70))   # luz macia para o rotulo
goblet(1.12,.45,.98); grapes(-1.2,-.30)
candle(-2.0,4.2,1.5); candle(-2.9,5.2,2.3); candle(2.7,5.2,2.0)
for i,(x,z) in enumerate([(-4.6,5.3),(-1.9,6.0),(1.4,5.6),(4.4,6.1),(3.0,4.4),(-3.4,4.1)]):
    o=lathe('lampada',sm([(0,0),(.1,.1),(.09,.22),(0,.3)],4),mat('lamp%d'%i,emit=(1,.55,.2),es=22),16); o.location=(x,11,z)
if sys.argv[2]=='w': cam((-.25,-10.5,2.0),(.12,0,1.52),76,.9,10.4)
else: cam((-1.7,-5.2,1.75),(.05,-.2,1.12),92,1.6,5.2)
t=time.time(); bpy.context.scene.render.filepath=sys.argv[1]; bpy.ops.render.render(write_still=True); print('TEMPO',round(time.time()-t,1))
