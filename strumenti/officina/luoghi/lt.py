import bpy,glob
from collections import Counter
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glob.glob('/opt/lavoro/obj/glb/0d7245*.glb')[0])
o=bpy.data.objects['Cylinder.002_0']; vs=[o.matrix_world@v.co for v in o.data.vertices]
for x0 in [x/10 for x in range(46,76,2)]:
    q=[v for v in vs if x0<=v.x<x0+.2 and v.z>1.7]
    if q: print('QQ',x0,len(q),'y',round(min(v.y for v in q),2),round(max(v.y for v in q),2),'z',round(min(v.z for v in q),2),round(max(v.z for v in q),2))
