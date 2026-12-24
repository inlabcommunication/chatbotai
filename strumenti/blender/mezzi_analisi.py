# Guarda un modello grezzo: elenco dei materiali e delle parti, foto di prova. Uso: blender.sh mezzi_analisi.py uscita.jpg file.glb
import bpy,sys,math
from mathutils import Vector
import numpy as np
usc,f=sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=f); bpy.context.view_layer.update()
me=[o for o in s.objects if o.type=='MESH']
P=np.concatenate([np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]) for o in me if len(o.data.vertices)]); lo,hi=P.min(0),P.max(0)
print('MOD',f[-40:],'dim',np.round(hi-lo,3),'lo',np.round(lo,3),'tri',sum(len(p.vertices)-2 for o in me for p in o.data.polygons),'obj',len(me))
d={}
for o in me:
    co=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices])
    for i,sl in enumerate(o.material_slots):
        vs=set(); n=0
        for p in o.data.polygons:
            if p.material_index==i: vs.update(p.vertices); n+=len(p.vertices)-2
        if n: q=(co[list(vs)]-lo)/max(hi-lo); d.setdefault(sl.material.name if sl.material else '-',[]).append((n,o.name[:22],q.min(0),q.max(0)))
fmt=lambda a:'/'.join('%.2f'%x for x in a)
for m,l in d.items():
    ma=bpy.data.materials.get(m); b=ma.node_tree.nodes.get('Principled BSDF') if ma and ma.use_nodes else None
    im=[n.image.name[:18]+str(n.image.size[0]) for n in ma.node_tree.nodes if n.type=='TEX_IMAGE' and n.image] if b else []
    l.sort(key=lambda t:-t[0]); print('*',m[:34],sum(t[0] for t in l),'c='+fmt(b.inputs['Base Color'].default_value[:3]) if b else '',im)
    for t in l[:7]: print('    ',t[0],t[1],fmt(t[2]),fmt(t[3]))
    if len(l)>7: print('     ...',len(l))
c=(lo+hi)/2; L=max(hi-lo)
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
su=bpy.data.lights.new('s','SUN'); su.energy=2.5; so=bpy.data.objects.new('s',su); s.collection.objects.link(so); so.rotation_euler=(.7,.3,.4)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; cam.type='ORTHO'; cam.ortho_scale=1.12
s.render.engine='CYCLES'; s.cycles.samples=8; s.cycles.use_denoising=True; s.cycles.max_bounces=4; s.render.resolution_x=560; s.render.resolution_y=350; s.view_settings.view_transform='Standard'
# telecamera normalizzata: scala tutto dentro un vuoto
r=bpy.data.objects.new('r',None); s.collection.objects.link(r)
for o in list(s.objects):
    if o.parent is None and o not in (r,so,co): o.parent=r
r.scale=(1/L,)*3; r.location=-c/L
import os
fo=[]
for i,(az,el) in enumerate([(35,20),(215,20),(90,3),(0,60)]):
    a,e=math.radians(az),math.radians(el); v=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); co.location=v*3; co.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    s.render.filepath=f'{usc}.{i}.png'; bpy.ops.render.render(write_still=True); fo.append(s.render.filepath)
