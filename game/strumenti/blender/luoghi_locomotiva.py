# Locomotiva a vapore da esposizione. Modello: "USATC S160 2-8-0 Steam Locomotive" di stevem4 (CC-BY): macchina che in Italia fu il gruppo 736. Scritte tolte, ricolorata, binario nostro.
import sys,glob; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from luoghi_base import *
MAT.update({'nero':(None,1,(.026,.026,.029),.38,.3),'rossol':(None,1,(.36,.018,.012),.45,.1),'acciaio':(None,1,(.42,.42,.43),.34,.85),'ottone':(None,1,(.55,.36,.12),.3,.9),'carbone':(None,1,(.012,.012,.013),.85,0),'ruggine':(None,1,(.17,.075,.035),.85,.2)})
def carica():
    prima=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=glob.glob('/opt/lavoro/obj/glb/0d7245*.glb')[0]); ob=[o for o in bpy.data.objects if o not in prima]; R=[]
    for o in sorted([o for o in ob if o.type=='MESH'],key=lambda o:o.name):
        if o.name.startswith('16m_base'): continue
        r={'Cylinder.002_0':.55,'Cylinder.000_0':.62,'Cylinder.001_0':.34}.get(o.name,.42); 
        w=o.modifiers.new('w','WELD'); w.merge_threshold=.0008; d=o.modifiers.new('d','DECIMATE'); d.ratio=r; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh(); me.calc_loop_triangles(); M=o.matrix_world
        vs=[M@v.co for v in me.vertices]; N=M.to_3x3().inverted().transposed(); R.append((o.name,[([vs[i] for i in t.vertices],(N@t.normal).normalized()) for t in me.loop_triangles])); e.to_mesh_clear()
    for o in ob: bpy.data.objects.remove(o)
    return R
G=lambda p:V((p.y,p.z+.42,p.x+1.7))
def costruisci(B):
    # massicciata, traversine, rotaie
    B.f([(-2.6,.05,-11.5),(2.6,.05,-11.5),(2.6,.05,11.5),(-2.6,.05,11.5)],'ghiaia',SU) if B.lod else B.piano([(-2.0,-11.3),(2.0,-11.3),(2.0,11.3),(-2.0,11.3)],.20,'ghiaia',passo=1.6)
    for a,b,n in (((-2.0,-11.3),(-2.0,11.3),-1),((2.0,-11.3),(2.0,11.3),1)): B.quad((a[0],.2,a[1]),(b[0],.2,b[1]),(b[0]+n*.55,-.15,b[1]),(a[0]+n*.55,-.15,a[1]),'ghiaia',(n,.6,0))
    for z,n in ((-11.3,-1),(11.3,1)): B.quad((-2,.2,z),(2,.2,z),(2.5,-.15,z+n*.5),(-2.5,-.15,z+n*.5),'ghiaia',(0,.5,n))
    B.cornicione([(-2.75,12),(2.75,12),(2.75,-12),(-2.75,-12)],-.1,[(0,0),(.0,.28),(-.03,.31),(-.17,.31),(-.2,.28),(-.2,.0)],'pietra',True)
    if not B.lod:
        for i in range(36): z=-10.9+i*.62; B.scatola(-1.28,1.28,.12,.265,z-.12,z+.12,'legno',.015,senza='b',tono=B.rnd.uniform(.7,1.05))
    for s in (-1,1): x=s*.7525; B.scatola(x-.07,x+.07,.255,.275,-11.1,11.1,'ruggine',senza='b'); B.scatola(x-.012,x+.012,.275,.37,-11.1,11.1,'ruggine',senza='b'); B.scatola(x-.036,x+.036,.37,.415,-11.1,11.1,'acciaio',.008)
    B.urto(-1.55,1.55,-9.2,9.6,0,4.3); 
    if B.lod:
        T=lambda x,y,z:V((x,2.75+.0+z,y))
        B.tornio((0,0,0),[(0,9.0),(.82,9.0),(.90,8.6),(.90,3.2),(1.0,3.0)][::-1],'nero',24,T); B.tornio((0,3.4,8.2),[(.28,0),(.24,.6),(.30,.75)],'nero',15); B.tornio((0,3.4,5.6),[(.42,0),(.40,.35),(0,.6)],'nero',15)
        B.scatola(-1.3,1.3,1.6,4.25,-1.4,.6,'nero'); B.scatola(-1.35,1.35,1.75,1.85,.6,8.9,'nero'); B.scatola(-1.3,1.3,1.1,1.55,8.8,9.3,'rossol'); B.scatola(-1.3,1.3,1.35,3.3,-9.0,-1.8,'nero'); B.scatola(-1.0,1.0,3.3,3.7,-8,-2.6,'carbone'); B.scatola(-.6,.6,.8,1.7,-9,8.9,'nero')
        for zc,r in ((1.05,.71),(2.65,.71),(4.15,.71),(5.75,.71),(8.05,.42),(-2.4,.45),(-4.05,.45),(-5.85,.45),(-7.5,.45)):
            for s in (-1,1): B.f([(s*.86,.42+r+r*math.cos(2*pi*i/10),zc+r*math.sin(2*pi*i/10)) for i in range(10)],'rossol',(s,0,0)); B.tornio((0,0,0),[(r,-.86),(r,-.72)] if s<0 else [(r,.72),(r,.86)],'acciaio',18,lambda x,y,z:V((y,.42+r+x,zc+z)))
        return
    ruote={'Cylinder.003_0':0,'Cylinder.004_0':0,'Cylinder.005_0':0,'Cylinder.006_0':0,'Cylinder.007_0':1,'Cylinder.008_0':1,'Cylinder.009_0':1,'Cylinder.010_0':1,'Cylinder_0':0}
    for nome,T in DATI:
        if nome in ruote:
            P=[p for t,_ in T for p in t if abs(p.y)<.80]; x0,x1=min(p.x for p in P),max(p.x for p in P); z0=min(p.z for p in P); r=max(p.z for p in P)/2-z0/2; cx=(min(p.x for p in P if p.z<z0+.15)+max(p.x for p in P if p.z<z0+.15))/2; cz=z0+r
        for t,n in T:
            c=(t[0]+t[1]+t[2])/3; m='nero'
            if nome in ruote:
                d=math.hypot(c.x-cx,c.z-cz); m='acciaio' if d>r*.90 or abs(c.y)>.90 else 'rossol'
            elif nome in('Cube.002_0',): m='rossol'
            elif nome in('Cube.004_0','Cube.006_0','Cube.008_0','Cube.007_0','Cube.005_0'): m='acciaio'
            elif nome=='Cylinder.001_0': m='ottone' if c.z>3.25 else 'nero'
            elif nome=='Cylinder.002_0': m='rossol' if (c.x>6.85 and c.z<1.25) or (c.z<.95 and -3.4<c.x<4.9 and abs(c.y)<.72) else 'acciaio' if (4.8<c.x<6.4 and abs(c.y)>1.28 and .6<c.z<.62) else 'nero'
            elif nome=='Cylinder.000_0': m='carbone' if c.z>2.55 and abs(c.y)<.85 and n.z>.2 and c.x>-9.4 else 'nero'
            elif nome in('Cube_0','Cube.001_0'): m='rossol'
            B.f([G(p) for p in t],m,V((n.y,n.z,n.x)))
    # lamiera liscia sui fianchi del tender (copre le lettere) con filetto e chiodi
    ym=max(abs(p.y) for nome,T in DATI if nome=='Cylinder.000_0' for t,_ in T for p in t if 1.4<p.z<2.4)
    for s in (-1,1):
        w=ym+.012; B.scatola(min(s*w,s*(w-.05)),max(s*w,s*(w-.05)),1.72,2.95,-8.75,-1.75,'nero',.01)
        for z in [-8.6+i*.33 for i in range(21)]:
            for y in (1.78,2.89): B.tornio((0,0,0),[(.022,0),(.016,.012),(0,.015)],'nero',5,lambda a,b,c_,s=s,z=z,y=y:V((s*(w+b),y+a,z+c_)))
        B.scatola(min(s*w,s*(w+.012)),max(s*w,s*(w+.012)),2.18,2.42,-5.6,-4.4,'ottone',.005); B.scatola(min(s*w,s*(w+.016)),max(s*w,s*(w+.016)),2.20,2.40,-5.58,-4.42,'nero')
    # portello della camera a fumo, volantino, fanali
    F=lambda x,y,z:V((x,3.23+z,8.02+y)); B.tornio((0,0,0),[(.93,-.1),(.93,.02),(.80,.03),(.78,.07),(.60,.14),(.35,.19),(0,.21)],'nero',30,F); B.tornio((0,0,0),[(.09,.19),(.09,.25),(0,.27)],'acciaio',12,F)
    for a in (.4,1.97,3.54,5.11): B.tubo(F(0,.25,0),F(.24*math.cos(a),.27,.24*math.sin(a)),.016,'acciaio',6)
    for k in range(10): a=2*pi*k/10+.3; B.tornio((0,0,0),[(.03,0),(.03,.05),(0,.055)],'nero',6,lambda x,y,z,a=a:F(.86*math.cos(a)+x,.02+y,.86*math.sin(a)+z))
    for x,y,z in ((0,4.28,8.0),(-.95,1.75,9.15),(.95,1.75,9.15)): Fz=lambda a,b,c_,x=x,y=y,z=z:V((x+a,y+c_,z+b)); B.tornio((0,0,0),[(0,-.16),(.10,-.14),(.13,0),(.145,.02),(.145,.05),(.125,.05)],'nero',16,Fz); B.tornio((0,0,0),[(.125,.045),(0,.05)],'bianco',16,Fz); B.scatola(x-.03,x+.03,y-.25,y-.10,z-.05,z+.02,'nero')
    # cartello e parapetto basso
    B.scatola(-3.6,-3.55,0,.95,8.5,8.55,'ferro'); B.scatola(-3.6,-3.55,0,.95,9.4,9.45,'ferro'); B.f([(-3.42,.85,8.4),(-3.42,.85,9.55),(-3.75,1.1,9.55),(-3.75,1.1,8.4)],'pietra',(.6,1,0)); B.f([(-3.42,.84,8.4),(-3.42,.84,9.55),(-3.75,1.09,9.55),(-3.75,1.09,8.4)],'ferro',(-.6,-1,0))
pulisci(); DATI=carica(); ORI=(-180,-197); ROT=round(pi/2,4)
print('triangoli locomotiva',sum(len(t) for _,t in DATI))
def mondo(L): return [[round(ORI[0]+x*math.cos(ROT)+z*math.sin(ROT),2),round(ORI[1]-x*math.sin(ROT)+z*math.cos(ROT),2)] for x,z in L]
produci('locomotiva',costruisci,ORI,ROT,mondo([(-2.9,-12.2),(2.9,-12.2),(2.9,12.2),(-2.9,12.2)]),0,extra=dict(fronte=0,nota='muso +z locale; con rot 1.5708 guarda a est'))
