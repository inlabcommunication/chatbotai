# Dati della testa di un modello della raccolta (punti, triangoli, trama, ossa) per viso_vero.py: strumenti/blender.sh strumenti/blender/viso_dati.py Male_Adult_11 uscita.npz
import bpy, sys, glob, os, numpy as np
mod, out = sys.argv[sys.argv.index('--') + 1:][:2]; D = glob.glob(os.environ.get('ROCKETBOX', '/home/user/microsoft/microsoft-rocketbox/Assets/Avatars') + f'/*/{mod}')[0]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=glob.glob(f'{D}/Export/{mod}_facial.fbx')[0], use_image_search=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); o = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda x: len(x.data.polygons)); me = o.data; me.calc_loop_triangles(); M = np.array(o.matrix_world)
V = np.array([v.co[:] for v in me.vertices]) @ M[:3, :3].T + M[:3, 3]; uv = me.uv_layers.active.data; T = me.loop_triangles
B = {b.name: list(arm.matrix_world @ b.head_local) for b in arm.data.bones}; g = {i.index: i.name for i in o.vertex_groups}; W = np.zeros((len(V), len(g)), 'f4')
for v in me.vertices:
    for q in v.groups: W[v.index, q.group] = q.weight
np.savez_compressed(out, V=V, F=np.array([t.vertices[:] for t in T]), UV=np.array([[uv[i].uv[:] for i in t.loops] for t in T]), mat=np.array([t.material_index for t in T]), nomi=[m.name for m in me.materials], ossa=list(B), pos=np.array(list(B.values())), W=W, gruppi=list(g.values()))
print('FATTO', len(V), len(T), [m.name for m in me.materials], V.min(0), V.max(0))
