# Dati per adattare il viso alle foto: corpo senza ritocchi e quanto sposta ogni comando del viso. strumenti/blender.sh strumenti/blender/viso_dati.py nome uscita.npz
import bpy, sys, os, glob, numpy as np
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from persone_elenco import ELENCO
nome, esce = sys.argv[sys.argv.index('--') + 1:][:2]; C = ELENCO[nome]; M = C['corpo']; bpy.ops.wm.read_factory_settings(use_empty=True)
m = TargetService.get_default_macro_info_dict(); m.update(gender=1. if C['sesso'] == 'm' else 0., age=M.get('eta', .5), muscle=M.get('muscoli', .5), weight=M.get('peso', .5), height=M.get('alto', .5), proportions=M.get('prop', .6))
if C['sesso'] == 'f': m.update(cupsize=M.get('seno', .45), firmness=M.get('sodo', .5))
m['race'] = {'asian': 0., 'caucasian': 1., 'african': 0.}; b = HumanService.create_human(macro_detail_dict=m, feet_on_ground=True, scale=.1); n = len(b.data.vertices)
def leggi(kb): a = np.zeros(n * 3, 'f'); kb.data.foreach_get('co', a); return a.reshape(-1, 3)
ks = b.data.shape_keys.key_blocks; base = leggi(ks[0]); V = base + sum((leggi(k) - base) * k.value for k in ks[1:]); mw = np.array(b.matrix_world); V = V @ mw[:3, :3].T + mw[:3, 3]
T = {}; R = [os.path.dirname(TargetService.target_full_path('head-round'))]; R = os.path.dirname(R[0])
for d in ('head', 'forehead', 'chin', 'cheek', 'mouth', 'nose', 'eyes', 'eyebrows', 'ears', 'neck', 'expression/units/caucasian'):
    for f in sorted(glob.glob(f'{R}/{d}/*.target*')):
        q = os.path.basename(f).split('.')[0]; k = TargetService.load_target(b, f, weight=0., name='x_' + q[:50]); k = k or b.data.shape_keys.key_blocks[-1]; T[d.split('/')[0] + '/' + q] = (leggi(k) - base) @ mw[:3, :3].T; b.shape_key_remove(k)
g = b.vertex_groups.get('body'); dentro = np.array([any(x.group == g.index for x in v.groups) for v in b.data.vertices]); F = []; UV = []; u = b.data.uv_layers[0].data; b.data.calc_loop_triangles()
for t in b.data.loop_triangles:
    if all(dentro[i] for i in t.vertices): F.append(t.vertices[:]); UV.append([u[l].uv[:] for l in t.loops])
np.savez(esce, V=V, F=np.array(F), UV=np.array(UV), nomi=np.array(list(T)), T=np.array(list(T.values()), 'f4')); print('visi', V.shape, len(F), len(T))
