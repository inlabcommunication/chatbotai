import bpy,math,sys
from mathutils import Vector
G='/opt/lavoro/obj/glb/'
# uid, lunghezza vera in metri, rotazione per avere il muso verso -Y, posizione
V=[('4bd4de8449e6414eab99e12abc76a3d2',4.1,0,(-5.2,0)),('15e67a3076494bb99ba7504c9913ceb5',2.35,0,(-2.35,-.6)),('e5d5f35870344bd4a005ef5599a63313',4.25,0,(1.0,0)),('888e37a3641d4f7b94bc1a39396e2441',4.8,0,(4.6,0))]
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
for uid,L,rot,pos in V:
    pre=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=G+uid+'.glb'); n=[o for o in bpy.data.objects if o not in pre]; bpy.context.view_layer.update()
    me=[o for o in n if o.type=='MESH']; p=[o.matrix_world@Vector(c) for o in me for c in o.bound_box]; lo=Vector([min(q[k] for q in p) for k in range(3)]); hi=Vector([max(q[k] for q in p) for k in range(3)]); d=hi-lo; k=L/max(d.x,d.y); c=(lo+hi)/2
    r=bpy.data.objects.new('r',None); s.collection.objects.link(r); r2=bpy.data.objects.new('r2',None); s.collection.objects.link(r2); r.parent=r2
    for o in n:
        if o.parent is None: o.parent=r
    r.location=(-c.x*k,-c.y*k,-lo.z*k); r.scale=(k,)*3; r2.location=(pos[0],pos[1],0); r2.rotation_euler=(0,0,math.radians(rot-32))
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; sk=nt.nodes.new('ShaderNodeTexSky'); sk.sun_elevation=math.radians(16); sk.sun_rotation=math.radians(215); sk.sun_intensity=.35; nt.links.new(sk.outputs[0],nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value=.22
m=bpy.data.meshes.new('p'); m.from_pydata([(-80,-80,0),(80,-80,0),(80,80,0),(-80,80,0)],[],[(0,1,2,3)]); o=bpy.data.objects.new('p',m); s.collection.objects.link(o); ma=bpy.data.materials.new('p'); ma.use_nodes=True; b=ma.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.13,.125,.12,1); b.inputs['Roughness'].default_value=.55; m.materials.append(ma)
c=bpy.data.cameras.new('c'); c.lens=33; co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; co.location=(-.4,-13.2,2.3); co.rotation_euler=(math.radians(83),0,0)
s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.render.resolution_x=1600; s.render.resolution_y=560; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=90; s.render.filepath='/tmp/gta/quattro.jpg'; bpy.ops.render.render(write_still=True)
