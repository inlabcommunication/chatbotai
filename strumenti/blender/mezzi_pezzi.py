# Tavola dei pezzi di un modello, ognuno in rosso sull'insieme grigio. Uso: blender.sh mezzi_pezzi.py uscita file.glb [sciolti|oggetti] [regex oggetti] [quanti]
import bpy,sys,math,re
from mathutils import Vector
import numpy as np
usc,f,modo,rx,N=(sys.argv[sys.argv.index('--')+1:]+['oggetti','.','40'])[:5]; N=int(N)
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=f); bpy.context.view_layer.update()
me=[o for o in s.objects if o.type=='MESH']
V=[];F=[];g=[];nomi=[];b=0
for o in me:
    o.data.calc_loop_triangles(); co=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); tr=np.array([t.vertices[:] for t in o.data.loop_triangles]).reshape(-1,3)
    if not len(tr): continue
    if modo=='sciolti':
        # componenti unite per posizione
        _,inv=np.unique(np.round(co,4 if np.ptp(co)<30 else 2),axis=0,return_inverse=True); inv=inv.ravel(); p=np.arange(inv.max()+1)
        t=inv[tr]
        while 1:
            m=p[t].min(1); q=p.copy()
            for k in range(3): np.minimum.at(q,t[:,k],m)
            q=q[q]
            if (q==p).all(): break
            p=q
        c=p[t[:,0]]
    else: c=np.zeros(len(tr),int)
    for u in np.unique(c):
        k=c==u; nomi.append((o.name,o.material_slots[0].material.name if o.material_slots else '-')); V.append(co); F.append(tr[k]+b); g.append(k.sum())
        b+=len(co) if 0 else 0
        F[-1]=tr[k]
# solo i pezzi richiesti
P=np.concatenate(V); lo,hi=P.min(0),P.max(0); L=max(hi-lo); c0=(lo+hi)/2
idx=[i for i in range(len(F)) if re.search(rx,nomi[i][0])]; idx.sort(key=lambda i:-g[i]); print('pezzi',len(idx)); idx=idx[:N]
def mat(n,c,a=1):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Alpha'].default_value=a; return m
R=mat('r',(.8,.05,.03)); G=mat('g',(.7,.7,.75),.10)
for o in list(s.objects): bpy.data.objects.remove(o)
col=8; pa=1.1; ax=0 if (hi-lo)[0]>(hi-lo)[1] else 1
tot=bpy.data.meshes.new('t'); fv=[];ff=[];b=0
for i in range(len(F)): 
    u,inv=np.unique(F[i],return_inverse=True); fv.append((V[i][u]-c0)/L); ff.append(inv.reshape(-1,3)+b); b+=len(u)
tot.from_pydata(np.concatenate(fv).tolist(),[],np.concatenate(ff).tolist()); tot.materials.append(G)
ri=math.radians(-35 if ax else 55)
for n,i in enumerate(idx):
    x,y=(n%col)*pa,-(n//col)*.75
    u,inv=np.unique(F[i],return_inverse=True); q=(V[i][u]-lo)/L; print(n,nomi[i][0][:24],nomi[i][1][:18],g[i],'/'.join('%.2f'%a for a in q.min(0)),'/'.join('%.2f'%a for a in q.max(0)))
    m=bpy.data.meshes.new('p'); m.from_pydata(((V[i][u]-c0)/L).tolist(),[],inv.reshape(-1,3).tolist()); m.materials.append(R)
    for me_ in (m,tot):
        o=bpy.data.objects.new('o',me_); s.collection.objects.link(o); o.location=(x,0,y); o.rotation_euler=(math.radians(22),0,0); 
        o.rotation_mode='XYZ'; from mathutils import Matrix
        o.matrix_world=Matrix.Translation((x,0,y))@Matrix.Rotation(math.radians(22),4,'X')@Matrix.Rotation(ri,4,'Z')
    cu=bpy.data.curves.new('t','FONT'); cu.body=str(n); cu.size=.12; o=bpy.data.objects.new('t',cu); s.collection.objects.link(o); o.location=(x-.5,-1,y+.22); o.rotation_euler=(math.pi/2,0,0); cu.materials.append(mat('k',(0,0,0)))
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
righe=(len(idx)-1)//col+1; cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; cam.type='ORTHO'; cc=min(col,len(idx)); W=cc*pa; H=righe*.75; cam.ortho_scale=max(W,H); co.location=((cc-1)*pa/2,-5,-(righe-1)*.75/2); co.rotation_euler=(math.pi/2,0,0)
s.render.engine='CYCLES'; s.cycles.samples=10; s.cycles.use_denoising=False; s.cycles.max_bounces=2; s.cycles.transparent_max_bounces=60; s.render.resolution_x=int(200*W); s.render.resolution_y=int(200*H); s.view_settings.view_transform='Standard'; s.render.image_settings.file_format='JPEG'; s.render.filepath=usc; bpy.ops.render.render(write_still=True)
