# Vista di lato con griglia ogni 20 cm (per tracciare le portiere) e di sopra. Uso: blender.sh mezzi_misura.py uscita.png uid giro lunghezza
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from mezzi_base import *
usc,uid,g,L=sys.argv[sys.argv.index('--')+1:][:4]; L=float(L)
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; p=carica(uid,float(g),L); rng=np.random.RandomState(3)
q=p.v[np.unique(p.f)]; print('dim',np.ptp(q,axis=0),'comp',p.cp.max()+1)
for i in np.unique(p.ob*100+p.ma):
    k=(p.ob*100+p.ma)==i; m=p.prendi(k); n=p.nma[i%100]; c=.15+.8*rng.rand(3); o,_=malla('a',m,tinta('m%d'%i,c,a=.25 if re.search('glass|GLASS',n) else 1)); o.data.materials[0].use_backface_culling=False
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
K=tinta('k',(0,0,0))
def riga(a,b,sp=.002):
    a,b=Vector(a),Vector(b); bpy.ops.mesh.primitive_cube_add(size=1,location=(a+b)/2); o=bpy.context.object; o.scale=[max(abs(x),sp) for x in (b-a)]; o.data.materials.append(K)
for i in range(-14,15): riga((1.4,i*.2,0),(1.4,i*.2,2),.004 if i%5==0 else .0012)
for i in range(0,13): riga((1.4,-3,i*.2),(1.4,3,i*.2),.004 if i%5==0 else .0012)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; cam.type='ORTHO'; cam.ortho_scale=L*1.04; co.location=(5,0,1.0); co.rotation_euler=(math.pi/2,0,math.pi/2)
su=bpy.data.lights.new('s','SUN'); su.energy=2; so=bpy.data.objects.new('s',su); s.collection.objects.link(so); so.rotation_euler=(0,.9,.3)
s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.max_bounces=3; s.cycles.transparent_max_bounces=30; s.render.resolution_x=1500; s.render.resolution_y=int(1500*2/(L*1.04)); s.view_settings.view_transform='Standard'; s.render.filepath=usc; bpy.ops.render.render(write_still=True)
