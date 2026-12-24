# blender -b -P provini.py -- uscita.jpg glb [glb...]   : rende ogni modello (3/4 anteriore) in una griglia; stampa misure, nodi, materiali
import bpy,sys,math,os
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; files=a[1:]
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.88,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
l=bpy.data.lights.new('s','SUN'); l.energy=3; o=bpy.data.objects.new('s',l); o.rotation_euler=(.8,.25,.7); s.collection.objects.link(o)
N=min(4,len(files)); dx=6
for i,f in enumerate(files):
    pre=set(bpy.data.objects)
    try: bpy.ops.import_scene.gltf(filepath=f)
    except Exception as e: print('ERR',f,e); continue
    nuovi=[x for x in bpy.data.objects if x not in pre]; mesh=[x for x in nuovi if x.type=='MESH']
    bpy.context.view_layer.update()
    if not mesh: continue
    pts=[m.matrix_world@Vector(c) for m in mesh for c in m.bound_box]
    lo=Vector([min(p[k] for p in pts) for k in range(3)]); hi=Vector([max(p[k] for p in pts) for k in range(3)]); d=hi-lo; sc=4/max(d.x,d.y,d.z,1e-6)
    print('MODELLO',i+1,os.path.basename(f)[:12],'misure',[round(v,2) for v in d],'mesh',len(mesh),'facce',sum(len(m.data.polygons) for m in mesh),'nomi',[m.name[:22] for m in mesh][:30],'mat',list({ms.material.name[:20] for m in mesh for ms in m.material_slots if ms.material})[:14])
    root=bpy.data.objects.new('r%d'%i,None); s.collection.objects.link(root)
    for x in nuovi:
        if x.parent is None: x.parent=root
    c=(lo+hi)/2; root.scale=(sc,)*3; gx,gy=(i%N)*dx,-(i//N)*dx
    root.rotation_euler=(0,0,math.radians(0)); root.location=(gx-c.x*sc,gy-c.y*sc,-lo.z*sc)
pl=bpy.data.meshes.new('p'); pl.from_pydata([(-99,-99,0),(99,-99,0),(99,99,0),(-99,99,0)],[],[(0,1,2,3)]); po=bpy.data.objects.new('p',pl); s.collection.objects.link(po); m=bpy.data.materials.new('p'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.35,.35,.36,1); pl.materials.append(m)
R=(len(files)+N-1)//N; cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=max(N*dx*1.02,R*dx*1.0*1.3); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co
cx,cy=(N-1)*dx/2,-(R-1)*dx/2; e=math.radians(35); az=math.radians(0); D=60
co.location=(cx,cy-D*math.cos(e),D*math.sin(e)+.8); co.rotation_euler=(math.pi/2-e,0,0)
s.render.engine='CYCLES'; s.cycles.samples=14; s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.render.resolution_x=1500; s.render.resolution_y=int(1500*max(.45,R*.66/N)); s.view_settings.view_transform='AgX'; s.render.image_settings.file_format='JPEG'; s.render.filepath=out; bpy.ops.render.render(write_still=True)
