# Attrezzi per i mezzi: carica un modello grezzo, lo raddrizza (muso verso -Y di Blender = +z nel gioco), lo tiene come tabelle numpy.
import bpy,sys,math,re,os
import numpy as np
from mathutils import Vector,Matrix
GREZZI='/opt/lavoro/obj/glb/'
def trova(uid): return GREZZI+[f for f in os.listdir(GREZZI) if f.startswith(uid) and f.endswith('.glb')][0]
class Pezzi:
    """v (n,3) vertici; f (m,3) triangoli; uv (m,3,2); nn (m,3,3) normali; ob, ma (m) indici di oggetto e materiale; cp (m) componente sciolta"""
    def __init__(s,**k): s.__dict__.update(k)
    def altro(s): return {'lo':s.lo,'hi':s.hi} if hasattr(s,'lo') else {}
    def prendi(s,k): return Pezzi(v=s.v,f=s.f[k],uv=s.uv[k],nn=s.nn[k],ob=s.ob[k],ma=s.ma[k],cp=s.cp[k],nob=s.nob,nma=s.nma,**s.altro(),**({'d':s.d[k],'nd':s.nd[k]} if hasattr(s,'d') else {}))
def componenti(v,f,ob,tol=5e-4):
    q=np.round(v/tol).astype(np.int64); _,inv=np.unique(q,axis=0,return_inverse=True); inv=inv.ravel()
    t=inv[f].astype(np.int64)+ob[:,None].astype(np.int64)*(inv.max()+1); u,t=np.unique(t,return_inverse=True); t=t.reshape(-1,3); p=np.arange(len(u))
    while 1:
        m=p[t].min(1); q=p.copy()
        for k in range(3): np.minimum.at(q,t[:,k],m)
        q=q[q]
        if (q==p).all(): break
        p=q
    _,c=np.unique(p[t[:,0]],return_inverse=True); return c.ravel()
def pulisci():
    for b in (bpy.data.meshes,bpy.data.materials,bpy.data.images):
        for x in [x for x in b if not x.users or b is bpy.data.materials and x.name not in('vernice',)]: b.remove(x)
def carica(uid,giro=0,lunga=4.0,asse=None):
    """giro in gradi intorno alla verticale; lunga = lunghezza vera in metri. Torna Pezzi con y=0 a meta e z=0 in basso"""
    pre=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=trova(uid)); bpy.context.view_layer.update()
    V=[];F=[];U=[];N=[];O=[];M=[];nob=[];nma=[];b=0; R=Matrix.Rotation(math.radians(giro),4,'Z')
    for o in [o for o in bpy.data.objects if o not in pre]:
        if o.type!='MESH': continue
        me=o.data; W=np.array(R@o.matrix_world); n=len(me.vertices); co=np.empty(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)@W[:3,:3].T+W[:3,3]
        me.calc_loop_triangles(); T=me.loop_triangles; m=len(T)
        if not m: continue
        tv=np.empty(m*3,int); T.foreach_get('vertices',tv); tl=np.empty(m*3,int); T.foreach_get('loops',tl); tm=np.empty(m,int); T.foreach_get('material_index',tm)
        cn=np.empty(len(me.loops)*3); me.corner_normals.foreach_get('vector',cn); NM=np.linalg.inv(W[:3,:3]).T; cn=cn.reshape(-1,3)@NM.T; cn/=np.linalg.norm(cn,axis=1,keepdims=True)+1e-12
        if me.uv_layers: uv=np.empty(len(me.loops)*2); me.uv_layers[0].uv.foreach_get('vector',uv); uv=uv.reshape(-1,2)
        else: uv=np.zeros((len(me.loops),2))
        f=tv.reshape(-1,3)
        if np.linalg.det(W[:3,:3])<0: f=f[:,::-1]; tl=tl.reshape(-1,3)[:,::-1].ravel()
        ms=[]
        for sl in o.material_slots:
            k=sl.material.name if sl.material else '-'
            if k not in nma: nma.append(k)
            ms.append(nma.index(k))
        V.append(co);F.append(f+b);U.append(uv[tl].reshape(-1,3,2));N.append(cn[tl].reshape(-1,3,3));O.append(np.full(m,len(nob)));M.append(np.array(ms or [0])[tm]);nob.append(o.name);b+=n
    v=np.concatenate(V);f=np.concatenate(F);us=np.unique(f);lo,hi=v[us].min(0),v[us].max(0);k=lunga/(hi-lo)[1]; v=(v-[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]])*k
    ob=np.concatenate(O); p=Pezzi(v=v,f=f,uv=np.concatenate(U),nn=np.concatenate(N),ob=ob,ma=np.concatenate(M),nob=nob,nma=nma); p.cp=componenti(v,f,ob)
    for o in [o for o in bpy.data.objects if o not in pre]: bpy.data.objects.remove(o)
    pulisci(); return p
def malla(nome,p,mat=None):
    """Pezzi -> oggetto Blender (vertici saldati), con uv e normali"""
    q=np.round(p.v[p.f.ravel()],5); u,inv=np.unique(q,axis=0,return_inverse=True); inv=inv.reshape(-1,3); ok=(inv[:,0]!=inv[:,1])&(inv[:,1]!=inv[:,2])&(inv[:,0]!=inv[:,2]); inv=inv[ok]
    me=bpy.data.meshes.new(nome); me.from_pydata(u.tolist(),[],inv.tolist()); l=me.uv_layers.new(name='UVMap'); l.uv.foreach_set('vector',p.uv[ok].ravel().astype(np.float32)); a=me.attributes.new('n0','FLOAT_VECTOR','CORNER'); a.data.foreach_set('vector',p.nn[ok].ravel().astype(np.float32))
    o=bpy.data.objects.new(nome,me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o,ok
def tinta(n,c,m=0,r=.5,a=1,e=0):
    t=bpy.data.materials.get(n) or bpy.data.materials.new(n); t.use_nodes=True; b=t.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c[:3],1); b.inputs['Metallic'].default_value=m; b.inputs['Roughness'].default_value=r; b.inputs['Alpha'].default_value=a
    if e: b.inputs['Emission Color'].default_value=(*c[:3],1); b.inputs['Emission Strength'].default_value=e
    t.use_backface_culling=True; return t

# ---------------------------------------------------------------- atlante
CAMPIONI={ # nome: (indice, colore lineare, metallo, ruvido, grana)
 'plastica':(0,(.020,.020,.022),0,.55,.10),'interni':(1,(.040,.038,.036),0,.82,.18),'pelle':(2,(.36,.24,.14),0,.62,.10),'gomma':(3,(.020,.020,.020),0,.88,.12),
 'cerchio':(4,(.47,.48,.50),.9,.32,.04),'cromo':(5,(.80,.80,.81),1,.10,0),'scuro':(6,(.10,.10,.11),.8,.48,.10),'fondo':(7,(.018,.017,.016),0,.95,.3),
 'vetroscuro':(8,(.012,.014,.016),0,.06,0),'tappeto':(9,(.028,.027,.028),0,.97,.45),'bianco':(10,(.80,.80,.78),0,.35,.03),'specchio':(11,(.72,.78,.84),1,.04,0),
 'rosso':(12,(.45,.008,.01),0,.22,0),'arancio':(13,(.85,.20,.01),0,.25,0),'capote':(14,(.030,.028,.027),0,.93,.35),'extra':(15,(.30,.30,.30),0,.5,.05)}
PIASTRE={'faro':(512,0,128,128),'stop':(640,0,64,64),'freccia':(640,64,64,64),'targa':(704,0,320,64),'faroq':(705,65,62,62)} # px dentro la striscia
def lin2s(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def leggi(im):
    w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); return a.reshape(h,w,4)[::-1].copy()   # riga 0 in alto, valori come nel file
def ridim(a,w,h):
    H,W=a.shape[:2]
    while W>=2*w and W%2==0: a=(a[:,::2]+a[:,1::2])/2; W//=2
    while H>=2*h and H%2==0: a=(a[::2]+a[1::2])/2; H//=2
    if (W,H)==(w,h): return a
    x=np.clip((np.arange(w)+.5)*W/w-.5,0,W-1); y=np.clip((np.arange(h)+.5)*H/h-.5,0,H-1); x0=x.astype(int); y0=y.astype(int); x1=np.minimum(x0+1,W-1); y1=np.minimum(y0+1,H-1); fx=(x-x0)[None,:,None]; fy=(y-y0)[:,None,None]
    return (a[y0][:,x0]*(1-fx)+a[y0][:,x1]*fx)*(1-fy)+(a[y1][:,x0]*(1-fx)+a[y1][:,x1]*fx)*fy
def scrivi(nome,a,colore):
    h,w=a.shape[:2]; im=bpy.data.images.new(nome,w,h,alpha=False,float_buffer=False); im.colorspace_settings.name='sRGB' if colore else 'Non-Color'; b=np.ones((h,w,4),np.float32); b[...,:3]=np.clip(a[...,:3],0,1); im.pixels.foreach_set(b[::-1].ravel()); im.update(); im.pack(); return im
class Atlante:
    """lato x alto; la striscia comune sta in fondo (128 px). mettere(nome, base, mr|(metallo,ruvido), (x,y,w,h))"""
    def __init__(s,lato=1024,alto=1024,campioni={}):
        s.w,s.h=lato,alto; s.c=np.zeros((alto,lato,3),np.float32); s.m=np.zeros((alto,lato,3),np.float32); s.m[...,1]=.8; s.r={}; Y=alto-128; rng=np.random.RandomState(4)
        im=bpy.data.images.load('/opt/lavoro/mezzi/tex/striscia.png'); a=leggi(im)[...,:3]; bpy.data.images.remove(im); s.c[Y:,:1024]=a; s.m[Y:,512:1024]=(0,.28,0); s.m[Y:Y+64,704:1024]=(0,.42,0)
        for n,(i,c,m,r,g) in {**CAMPIONI,**campioni}.items():
            i=CAMPIONI[n][0]; x,y=(i%8)*64,Y+(i//8)*64; k=1+g*(rng.rand(64,64,1)-.5)*2*.8; s.c[y:y+64,x:x+64]=lin2s(np.array(c)*k); s.m[y:y+64,x:x+64]=(0,r,m); s.r[n]=(x+32,y+32,0,0)
        for n,(x,y,w,h) in PIASTRE.items(): s.r[n]=(x+1.5,Y+y+1.5,w-3,h-3)
    def metti(s,n,base,mr,q):
        x,y,w,h=q; s.c[y:y+h,x:x+w]=ridim(base[...,:3],w,h)
        if isinstance(mr,tuple): s.m[y:y+h,x:x+w]=(0,mr[1],mr[0])
        else: s.m[y:y+h,x:x+w]=ridim(mr[...,:3],w,h)
        s.r[n]=(x,y,w,h)
    def uv(s,n,uv):
        x,y,w,h=s.r[n]; return np.stack([(x+uv[...,0]*w)/s.w,1-(y+(1-uv[...,1])*h)/s.h],-1)
def immagini(uid):
    """texture dei materiali di un GLB: {materiale: {base,mr,nrm}} come tabelle"""
    pre=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=trova(uid)); R={}; fatti={}
    def cerca(inp,giri=0):
        for l in inp.links:
            n=l.from_node
            if n.type=='TEX_IMAGE': return n.image
            for i in n.inputs:
                r=cerca(i,giri+1) if giri<6 else None
                if r: return r
    for o in [o for o in bpy.data.objects if o not in pre]:
        if o.type=='MESH':
            for sl in o.material_slots:
                m=sl.material
                if m and m.name not in R and m.use_nodes:
                    b=m.node_tree.nodes.get('Principled BSDF'); d={}
                    if b:
                        for k,i in (('base','Base Color'),('mr','Roughness'),('nrm','Normal')):
                            im=cerca(b.inputs[i])
                            if im and im.size[0]:
                                if im.name not in fatti: fatti[im.name]=leggi(im)
                                d[k]=fatti[im.name]
                    R[m.name]=d
        bpy.data.objects.remove(o)
    pulisci(); return R

# ---------------------------------------------------------------- lavori sui pezzi
def unisci(L):
    L=[p for p in L if p is not None and len(p.f)]; b=0; F=[]
    for p in L: F.append(p.f+b); b+=len(p.v)
    r=Pezzi(v=np.concatenate([p.v for p in L]),f=np.concatenate(F),nob=L[0].nob,nma=L[0].nma,**L[0].altro(),**{k:np.concatenate([getattr(p,k) for p in L]) for k in ('uv','nn','ob','ma','cp','d','nd')}); return r
def normali(v,f,ang=40):
    """normali per angolo, pesate con l'area"""
    q=np.round(v/2e-4).astype(np.int64); _,inv=np.unique(q,axis=0,return_inverse=True); g=inv.ravel()[f]; e1=v[f[:,1]]-v[f[:,0]]; e2=v[f[:,2]]-v[f[:,0]]; fn=np.cross(e1,e2); A=np.linalg.norm(fn,axis=1,keepdims=True); u=fn/(A+1e-12); r=np.zeros((len(f),3,3)); c=math.cos(math.radians(ang))
    vic={}
    for i,t in enumerate(g):
        for k in t: vic.setdefault(k,[]).append(i)
    for i,t in enumerate(g):
        for j,k in enumerate(t):
            w=np.array(vic[k]); w=w[u[w]@u[i]>c]; r[i,j]=fn[w].sum(0) if len(w) else fn[i]
    return r/(np.linalg.norm(r,axis=2,keepdims=True)+1e-12)
def nuovo(p,v,f,dest,nodo='corpo',ang=40,uv=None,nn=None):
    v=np.asarray(v,float); f=np.asarray(f,int); m=len(f)
    return Pezzi(v=v,f=f,uv=np.zeros((m,3,2)) if uv is None else uv,nn=normali(v,f,ang) if nn is None else nn,ob=np.full(m,-1),ma=np.full(m,-1),cp=np.full(m,-1),d=np.full(m,dest,object),nd=np.full(m,nodo,object),nob=p.nob,nma=p.nma,**p.altro())
def quadri(F): return [t for a,b,c,d in F for t in ((a,b,c),(a,c,d))]
def tubo(p,via,sez,dest,nodo='corpo',chiuso=False,ang=50,su=(0,0,1),tappi=True):
    """sweep di una sezione [(a,b)] lungo una via [(x,y,z)]: a = di lato, b = verso l'alto"""
    via=np.asarray(via,float); n=len(via); m=len(sez); V=[]
    for i in range(n):
        t=(via[(i+1)%n]-via[i-1]) if chiuso else via[min(i+1,n-1)]-via[max(i-1,0)]; t/=np.linalg.norm(t); l=np.cross(t,su); l/=np.linalg.norm(l)+1e-9; s=np.cross(l,t); q=sez[i] if np.ndim(sez)==3 else sez
        V+=[via[i]+l*a+s*b for a,b in q]
    m=len(V)//n; F=[]
    for i in range(n if chiuso else n-1):
        j=(i+1)%n
        for k in range(m): F.append((i*m+k,j*m+k,j*m+(k+1)%m,i*m+(k+1)%m))
    F=quadri(F)
    if not chiuso and tappi: F+=[(0,k,k+1) for k in range(1,m-1)]+[((n-1)*m,(n-1)*m+k+1,(n-1)*m+k) for k in range(1,m-1)]
    r=nuovo(p,V,F,dest,nodo,ang); 
    c=np.cross(r.v[r.f[:,1]]-r.v[r.f[:,0]],r.v[r.f[:,2]]-r.v[r.f[:,0]]); ce=r.v[r.f].mean(1); vi=via[np.argmin(((ce[:,None]-via[None])**2).sum(2),1)]
    if (np.einsum('ij,ij->i',c,ce-vi)).sum()<0: r=nuovo(p,V,[t[::-1] for t in F],dest,nodo,ang)
    return r
def cerchio(r,n=10,s=1): return [(math.cos(2*math.pi*k/n)*r,math.sin(2*math.pi*k/n)*r*s) for k in range(n)]
def scatola(p,c,m,dest,nodo='corpo',smusso=.0):
    x,y,z=m; b=min(smusso,min(m)*.9); V=[];F=[]
    if not b: V=[(c[0]+sx*x,c[1]+sy*y,c[2]+sz*z) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]; F=quadri([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); return nuovo(p,V,F,dest,nodo,30)
    import bmesh; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bmesh.ops.scale(bm,vec=(x,y,z),verts=bm.verts); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=2,affect='EDGES',profile=.5); bmesh.ops.triangulate(bm,faces=bm.faces[:]); bm.verts.index_update(); V=[(v.co.x+c[0],v.co.y+c[1],v.co.z+c[2]) for v in bm.verts]; F=[[v.index for v in f.verts] for f in bm.faces]; bm.free(); return nuovo(p,V,F,dest,nodo,50)
def taglia(p,sel,punto,norm,tocca=None):
    """divide i triangoli scelti lungo un piano; tocca(P0,P1) dice se il pezzo di taglio serve"""
    n=np.asarray(norm,float); d=(p.v@n)-np.dot(punto,n); D=d[p.f]; k=np.where(sel&(D.min(1)<-1e-5)&(D.max(1)>1e-5))[0]; V=[];F=[];U=[];N=[];O=[];b=len(p.v); via=np.zeros(len(p.f),bool); ext=[]
    for i in k:
        t=p.f[i]; s=D[i]; a=[j for j in range(3) if (s[j]>=0)!=(s[(j+1)%3]>=0)]
        if len(a)!=2: continue
        P=[];
        for j in a:
            q=(j+1)%3; w=s[j]/(s[j]-s[q]); P.append((p.v[t[j]]*(1-w)+p.v[t[q]]*w,p.uv[i,j]*(1-w)+p.uv[i,q]*w,p.nn[i,j]*(1-w)+p.nn[i,q]*w))
        if tocca and not tocca(P[0][0],P[1][0]): continue
        via[i]=True; base=b+len(V); V+=[P[0][0],P[1][0]]; j0,j1=a; # giro: ... j0 | P0 | ... j1 | P1
        poli=([('v',(j0+1)%3)]+([('v',j1)] if j1!=(j0+1)%3 else [])+[('n',1),('n',0)], [('v',(j1+1)%3)]+([('v',j0)] if j0!=(j1+1)%3 else [])+[('n',0),('n',1)])
        for Q in poli:
            if len(Q)<3: continue
            g=lambda e:(t[e[1]],p.uv[i,e[1]],p.nn[i,e[1]]) if e[0]=='v' else (base+e[1],P[e[1]][1],P[e[1]][2])
            Q=[g(e) for e in Q]
            for z in range(1,len(Q)-1): T=(Q[0],Q[z],Q[z+1]); F.append([a_[0] for a_ in T]); U.append([a_[1] for a_ in T]); N.append([a_[2] for a_ in T]); O.append(i)
    if not F: return p
    r=p.prendi(~via); O=np.array(O); r.v=np.concatenate([p.v,np.array(V)]); r.f=np.concatenate([r.f,np.array(F)]); r.uv=np.concatenate([r.uv,np.array(U)]); r.nn=np.concatenate([r.nn,np.array(N)])
    for a in ('ob','ma','cp','d','nd'): setattr(r,a,np.concatenate([getattr(r,a),getattr(p,a)[O]]))
    return r
def in_poli(P,q):
    q=np.asarray(q); r=np.zeros(len(P),bool); j=len(q)-1
    for i in range(len(q)):
        a,b=q[i],q[j]; c=(a[1]>P[:,1])!=(b[1]>P[:,1]); x=(b[0]-a[0])*(P[:,1]-a[1])/((b[1]-a[1]) or 1e-9)+a[0]; r^=c&(P[:,0]<x); j=i
    return r
def tagliaporta(p,q,xest=.45,xint=.66,interni=('interni','pelle'),vie=None):
    """ritaglia le due portiere lungo il poligono q [(y,z)]: pelle esterna oltre xest, pareti interne oltre xint"""
    q=[np.array(a,float) for a in q]; int_=lambda p:np.array([d in interni or str(d).startswith('int:') for d in p.d])
    def scelti(p): c=np.abs(p.v[p.f].mean(1)[:,0]); return (p.nd=='corpo')&(c>np.where(int_(p),xint,xest))
    for i in range(len(q)):
        a,b=q[i],q[(i+1)%len(q)]; t=b-a; L=np.linalg.norm(t); t=t/L; n=(0,-t[1],t[0])
        def tocca(P0,P1,a=a,t=t,L=L): u=sorted(((P0[1]-a[0])*t[0]+(P0[2]-a[1])*t[1],(P1[1]-a[0])*t[0]+(P1[2]-a[1])*t[1])); return u[1]>-.004 and u[0]<L+.004
        p=taglia(p,scelti(p),(0,a[0],a[1]),n,tocca)
    c=p.v[p.f].mean(1); k=scelti(p)&in_poli(c[:,1:],q); p.nd=p.nd.copy(); p.nd[k&(c[:,0]>0)]='porta_as'; p.nd[k&(c[:,0]<0)]='porta_ad'; return p
def bordi(p,a,b):
    """lati in comune fra due gruppi di triangoli (maschere): lista di coppie di punti orientate come nel gruppo a"""
    q=np.round(p.v/3e-4).astype(np.int64); _,inv=np.unique(q,axis=0,return_inverse=True); inv=inv.ravel(); E={}
    for t in p.f[b]:
        for j in range(3): E[(inv[t[(j+1)%3]],inv[t[j]])]=1
    return [(p.v[t[j]],p.v[t[(j+1)%3]]) for t in p.f[a] for j in range(3) if (inv[t[j]],inv[t[(j+1)%3]]) in E]
def libero(p,a):
    q=np.round(p.v/3e-4).astype(np.int64); _,inv=np.unique(q,axis=0,return_inverse=True); inv=inv.ravel(); E={}
    for t in p.f[a]:
        for j in range(3): E[(inv[t[j]],inv[t[(j+1)%3]])]=1
    return [(p.v[t[j]],p.v[t[(j+1)%3]]) for t in p.f[a] for j in range(3) if (inv[t[(j+1)%3]],inv[t[j]]) not in E]
def risvolto(p,L,dx,dest,nodo,gira=False):
    """fascia che rientra di dx (vettore) da una lista di lati: da' spessore ai tagli"""
    if not L: return None
    V=[];F=[]
    for a,b in L: n=len(V); V+=[a,b,b+dx,a+dx]; F+=[(n,n+2,n+1),(n,n+3,n+2)] if not gira else [(n,n+1,n+2),(n,n+2,n+3)]
    return nuovo(p,V,F,dest,nodo,30)
def semplifica(p,sel,rap,ang=40):
    """riduce i triangoli scelti (Decimate) tenendo destinazione e nodo; le normali si rifanno per angolo"""
    if rap>=1 or not sel.any(): return p
    out=[p.prendi(~sel)]
    chiavi=np.array([f'{a}|{b}|{o}' for a,b,o in zip(p.d,p.nd,p.ob)],object)
    for c in np.unique(chiavi[sel]):
        k=sel&(chiavi==c)
        if k.sum()<24: out.append(p.prendi(k)); continue
        o,ok=malla('tmp',p.prendi(k)); m=o.modifiers.new('d','DECIMATE'); m.ratio=rap; dg=bpy.context.evaluated_depsgraph_get(); me=o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); T=me.loop_triangles; n=len(T)
        v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); f=np.empty(n*3,int); T.foreach_get('vertices',f); l=np.empty(n*3,int); T.foreach_get('loops',l); uv=np.empty(len(me.loops)*2); me.uv_layers[0].uv.foreach_get('vector',uv); i=np.where(k)[0][0]
        q=nuovo(p,v,f.reshape(-1,3),p.d[i],p.nd[i],ang,uv.reshape(-1,2)[l].reshape(-1,3,2)); q.ob[:]=p.ob[i]; q.ma[:]=p.ma[i]; out.append(q); bpy.data.objects.remove(o)
    return unisci(out)
def raggi(p,sel,n=24,dist=.7,terra=True):
    """luce che manca (0..1) nei vertici dei triangoli scelti, per angolo"""
    from mathutils.bvhtree import BVHTree
    occ=~np.isin(p.d,('vetro',)); B=BVHTree.FromPolygons(p.v.tolist(),p.f[occ].tolist()); P=p.v[p.f[sel]].reshape(-1,3); N=p.nn[sel].reshape(-1,3); q=np.round(np.concatenate([P/.004,N*4],1)).astype(np.int64); _,pr,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); r=np.zeros(len(pr))
    g=np.arange(n)+.5; ph=g*2.399963; z=np.sqrt(1-g/n); rr=np.sqrt(g/n); D=np.stack([np.cos(ph)*rr,np.sin(ph)*rr,z],1)
    for i,j in enumerate(pr):
        nn=N[j]; a=np.array([1.,0,0]) if abs(nn[0])<.8 else np.array([0,1.,0]); t=np.cross(nn,a); t/=np.linalg.norm(t)+1e-9; b=np.cross(nn,t); W=D[:,:1]*t+D[:,1:2]*b+D[:,2:]*nn; o=P[j]+nn*.004; s=0
        for w in W:
            h=B.ray_cast(o,w,dist)[3]
            if h is not None: s+=1-(h/dist)**2*.7
            elif terra and w[2]<-.05 and o[2]/-w[2]<dist: s+=.45
        r[i]=s/n
    return r[inv].reshape(-1,3)

def ammorbidisci(p,sel,giri=3,ang=35):
    """lamiere un po' ammaccate: media le normali con i vicini, senza passare gli spigoli veri"""
    k=np.where(sel)[0]; f=p.f[k]; q=np.round(p.v/3e-4).astype(np.int64); _,inv=np.unique(q,axis=0,return_inverse=True); g=inv.ravel()[f]; n=normali(p.v,f,ang); c=math.cos(math.radians(ang)); vic={}
    for i,t in enumerate(g):
        for j,v in enumerate(t): vic.setdefault(v,[]).append((i,j))
    e=[np.array(vic[v]) for v in g.ravel()]
    for _ in range(giri):
        m=n.mean(1); r=n.copy(); A=n[:, [1,2,0]]+n[:, [2,0,1]]
        for h in range(len(g)*3):
            i,j=divmod(h,3); w=e[h]; w=w[(n[w[:,0],w[:,1]]@n[i,j])>c]; 
            if len(w): r[i,j]=n[w[:,0],w[:,1]].sum(0)+A[w[:,0],w[:,1]].sum(0)*.8
        n=r/(np.linalg.norm(r,axis=2,keepdims=True)+1e-12)
    p.nn=p.nn.copy(); p.nn[k]=n; return p

def sagoma(p,tet,cuci=.006,ang=50,doppi=False):
    """versione da lontano: butta le facce che da fuori non si vedono, cuce tutto in un'unica pelle e la riduce"""
    import bmesh; from mathutils.bvhtree import BVHTree
    q=p.v[p.f]; c=q.mean(1); n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; B=BVHTree.FromPolygons(p.v.tolist(),p.f.tolist()); W=[]
    for z in(-.04,.06,.25,.55): W+=[(math.cos(a+z*5)*math.sqrt(1-z*z),math.sin(a+z*5)*math.sqrt(1-z*z),z) for a in np.arange(20)*math.pi/10]
    W=np.array(W+[(0,0,1)]); W/=np.linalg.norm(W,axis=1,keepdims=True); vis=np.zeros(len(c),bool)
    dop=np.array([doppi and str(d)=='vetroscuro' for d in p.d])
    for i in range(len(c)):
        s=0
        for w in W[(np.abs(W@n[i]) if dop[i] else W@n[i])>.08]:
            if B.ray_cast(c[i]+n[i]*(.003 if w@n[i]>0 else -.003),w)[0] is None:
                s+=1
                if s>1: vis[i]=True; break
    p=p.prendi(vis); D=np.unique(p.d.astype(str)); ix={d:i for i,d in enumerate(D)}; bm=bmesh.new(); u=bm.loops.layers.uv.new('u'); g=np.unique(p.f); V={int(i):bm.verts.new(p.v[i]) for i in g}
    for t,uv,d in zip(p.f,p.uv,p.d):
        try: f=bm.faces.new([V[int(i)] for i in t])
        except ValueError: continue
        f.material_index=ix[str(d)]
        for l,a in zip(f.loops,uv): l[u].uv=a
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=cuci); me=bpy.data.meshes.new('sg'); bm.to_mesh(me); bm.free()
    for d in D: me.materials.append(bpy.data.materials.new('sg_'+d))
    o=bpy.data.objects.new('sg',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,tet/max(1,len(me.polygons))); o2=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); o2.calc_loop_triangles(); T=o2.loop_triangles; k=len(T)
    v=np.empty(len(o2.vertices)*3); o2.vertices.foreach_get('co',v); v=v.reshape(-1,3); f=np.empty(k*3,int); T.foreach_get('vertices',f); l=np.empty(k*3,int); T.foreach_get('loops',l); mi=np.empty(k,int); T.foreach_get('material_index',mi); uv=np.empty(len(o2.loops)*2); o2.uv_layers[0].uv.foreach_get('vector',uv); f=f.reshape(-1,3); uv=uv.reshape(-1,2)[l].reshape(-1,3,2)
    L=[]; nn=normali(v,f,ang)
    for i in np.unique(mi): j=mi==i; q=nuovo(p,v,f[j],D[i],'corpo',ang,uv[j]); q.nn=nn[j]; L.append(q)
    bpy.data.objects.remove(o); print('sagoma',vis.sum(),'->',k); return unisci(L)
