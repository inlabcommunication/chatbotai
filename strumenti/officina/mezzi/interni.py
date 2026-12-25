import sys; sys.path.insert(0,'/home/user/chatbotai/game/strumenti/blender')
from mezzi_base import *
usc=sys.argv[sys.argv.index('--')+1]
L=[('sportiva','e5d5',0,4.24,0),('toro','888e',0,4.84,0),('berlina','7fd6',90,4.66,0),('suv','2866',90,4.34,0),('panda','72669',90,3.42,0),('utilitaria','f57b',90,3.84,0),('media','055f',90,4.2,0),('cittadina','122a',90,3.8,0),('furgone','8a65',0,5,0),('magg','4bd4',0,4.13,0),('cinq','0d15',0,2.97,0),('ape2','f07c',0,2.66,0)]
import numpy as np
for n,u,g,l,_ in []:
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; p=carica(u,g,l); H=p.v[:,2].max()
    gl=np.array([bool(re.search('glass|window|vetr|headli',x,re.I)) for x in p.nma])[p.ma]
    if n=='magg': gl=np.array([x in('Object_5',) for x in p.nob])[p.ob]
    q=p.v[p.f].mean(1); k=~gl&(q[:,2]<H*.80)|~gl&(n=='ape2'); o,_=malla('a',p.prendi(k),tinta('g',(.6,.6,.6))); o.data.materials[0].use_backface_culling=False
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; cam.type='ORTHO'; cam.ortho_scale=l*.62
    v=Vector((.55,-.45,.75)).normalized(); co.location=v*8+Vector((0,.15,.7)); co.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.max_bounces=2; s.render.resolution_x=600; s.render.resolution_y=480; s.view_settings.view_transform='Standard'; s.render.filepath=f'{usc}.{n}.png'; bpy.ops.render.render(write_still=True)
# lati con texture
for n,u,g,l in (('toro','888e',0,4.84),):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; bpy.ops.import_scene.gltf(filepath=trova(u)); bpy.context.view_layer.update()
    P=np.concatenate([np.array([(o.matrix_world@Vector(c))[:] for c in o.bound_box]) for o in s.objects if o.type=='MESH']); lo,hi=P.min(0),P.max(0); k=(hi-lo)[1]/l
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.6
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; cam.type='ORTHO'; cam.ortho_scale=l*k/2; cam.clip_end=1e5; co.location=(hi[0]+5*k,(lo+hi)[1]/2,lo[2]+.7*k); co.rotation_euler=(math.pi/2,0,math.pi/2)
    s.render.engine='CYCLES'; s.cycles.samples=12; s.render.resolution_x=1200; s.render.resolution_y=int(1200*1.4/(l/2)); s.view_settings.view_transform='Standard'; s.render.filepath=f'{usc}.{n}_lato.png'; bpy.ops.render.render(write_still=True)
