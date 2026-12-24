import bpy,sys,glob,math
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glob.glob('/opt/lavoro/obj/glb/0d7245*.glb')[0])
from mathutils import Vector as V
import colorsys
for i,o in enumerate(sorted([o for o in bpy.context.scene.objects if o.type=='MESH'],key=lambda o:o.name)):
    c=[o.matrix_world@V(b) for b in o.bound_box]; mn=[round(min(p[k] for p in c),1) for k in range(3)]; mx=[round(max(p[k] for p in c),1) for k in range(3)]; h=i*.382%1; m=bpy.data.materials.new('x'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(*colorsys.hsv_to_rgb(h,.8,.9),1); o.data.materials.clear(); o.data.materials.append(m)
    print(i,o.name,len(o.data.polygons),mn,mx,'tinta',round(h*360))
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=6; s.cycles.use_denoising=False; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); s.view_settings.view_transform='Standard'; s.render.resolution_x=1500; s.render.resolution_y=480
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera=c; c.data.lens=60
for k,(p) in enumerate([(9,-26,5),(-9,26,7)]):
    al=[o for o in s.objects if o.type=='MESH']; P=[o.matrix_world@V(b) for o in al for b in o.bound_box]; ct=sum(P,V())/len(P); c.location=ct+V(p); c.rotation_euler=(ct-c.location).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'/opt/lavoro/luoghi/l{k}.png'; bpy.ops.render.render(write_still=True)
