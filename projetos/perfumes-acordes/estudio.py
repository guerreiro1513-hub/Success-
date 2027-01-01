import sys,os; from frascos import *; from cena import cam,setup
k,ang,out=sys.argv[1],sys.argv[2],sys.argv[3]
for a in ang.split(','):
    reset(); s=setup(520,900,48); f=frasco(k); f.rotation_euler[2]=math.radians(float(a)); w=s.world or bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.30,.34,.40,1); w.node_tree.nodes['Background'].inputs[1].default_value=.5
    add('chao',[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[(0,1,2,3)],mat('c',(.25,.25,.27),.4),False); area((-5,-5,5),(0,0,1.5),1.4,500,(1,1,1),6); area((5,1,4),(0,0,1.5),1,400,(1,.9,.8),6); area((0,-9,4),(0,0,1.5),3,200,(1,1,1))
    cam((0,-16,4),(0,0,1.75),125,12); s.render.filepath=f'{out}_{a}.png'; bpy.ops.render.render(write_still=True)
