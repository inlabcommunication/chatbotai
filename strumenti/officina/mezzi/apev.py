import sys; sys.path.insert(0,'/home/user/chatbotai/game/strumenti/blender')
from mezzi_base import *
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; p=carica('f07c',0,2.66); rng=np.random.RandomState(5)
for c in np.unique(p.cp):
    k=p.cp==c; o,_=malla('a%d'%c,p.prendi(k),tinta('m%d'%c,.25+.7*rng.rand(3))); o.data.materials[0].use_backface_culling=False
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
su=bpy.data.lights.new('s','SUN'); su.energy=2; so=bpy.data.objects.new('s',su); s.collection.objects.link(so); so.rotation_euler=(.6,.3,-.4)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; cam.type='ORTHO'
s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.max_bounces=3; s.render.resolution_x=700; s.render.resolution_y=560; s.view_settings.view_transform='Standard'
for i,(v,t,z) in enumerate([((0,-1,.02),(0,0,.72),1.9),((.6,-.8,.25),(0,-.7,.75),1.9),((1,.02,.02),(0,-.7,.75),1.9),((-1,.02,.02),(0,-.7,.75),1.9),((.3,1,.35),(0,0,.6),2.4),((-.5,-.8,-.25),(0,0,.6),2.4)]):
    v=Vector(v).normalized(); co.location=Vector(t)+v*6; co.rotation_euler=v.to_track_quat('Z','Y').to_euler(); cam.ortho_scale=z; s.render.filepath=f'/opt/lavoro/mezzi/an/ap{i}.png'; bpy.ops.render.render(write_still=True)
