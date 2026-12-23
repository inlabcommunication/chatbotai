# Costruisce i mezzi del gioco dai modelli grezzi (CC-BY). Uso: blender.sh mezzi_fai.py nome [cartella]  -> <cartella>/<nome>.glb e .json (meta); poi mezzi.sh li impacca.
import sys,os,json; sys.path.insert(0,os.path.dirname(__file__))
from mezzi_base import *
arg=sys.argv[sys.argv.index('--')+1:]; OUT=arg[1] if len(arg)>1 else '/opt/lavoro/mezzi/out'
INT=('interni','pelle','tappeto')
def regole(p,R):
    """R: [(dest,nodo,{ob,ma,box,min,max})] la prima che vale vince; box sta sul contorno del pezzo sciolto, in metri"""
    n=len(p.f); p.d=np.full(n,'plastica',object); p.nd=np.full(n,'corpo',object); fatto=np.zeros(n,bool); q=p.v[p.f]; C=p.cp.max()+1; lo=np.full((C,3),1e9); hi=-lo; num=np.bincount(p.cp,minlength=C)
    for k in range(3): np.minimum.at(lo,p.cp,q[:,k]); np.maximum.at(hi,p.cp,q[:,k])
    p.lo,p.hi=np.vstack([lo,[[0,0,0]]]),np.vstack([hi,[[0,0,0]]]); cx=((lo+hi)/2)[p.cp]
    for d,nd,o in R:
        k=~fatto
        if 'ob' in o: k&=np.array([bool(re.search(o['ob'],x)) for x in p.nob])[p.ob]
        if 'ma' in o: k&=np.array([bool(re.search(o['ma'],x)) for x in p.nma])[p.ma]
        if 'box' in o: b=o['box']; ok=np.all([(lo[:,i]>=b[2*i]-.005)&(hi[:,i]<=b[2*i+1]+.005) for i in range(3)],0); ok2=np.all([(-hi[:,0]>=b[0]-.005)&(-lo[:,0]<=b[1]+.005),(lo[:,1]>=b[2]-.005)&(hi[:,1]<=b[3]+.005),(lo[:,2]>=b[4]-.005)&(hi[:,2]<=b[5]+.005)],0) if o.get('due',1) else ok; k&=(ok|ok2)[p.cp]
        if 'c' in o: k&=o['c'](q.mean(1))
        if 'min' in o: k&=num[p.cp]>=o['min']
        if 'max' in o: k&=num[p.cp]<=o['max']
        p.d[k]=d; fatto|=k
        p.nd[k]=nd if nd not in('porta','ruota') else [nd+('_as' if x>0 else '_ad') if nd=='porta' else nd for x in cx[k,0]]
    p=p.prendi(p.d!='togli'); return p
def neutra(a,cosa):
    """rende neutra la vernice in una texture: cosa(rgb)->maschera 0..1"""
    c=a[...,:3]; k=cosa(c)[...,None]; l=c.max(-1,keepdims=True); m=np.median(l[k[...,0]>.9]) if (k>.9).any() else 1; r=a.copy(); r[...,:3]=c*(1-k)+np.clip(l/m*.93,0,1)*k; return r
def liscio(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def cambia(p,k,d=None,nd=None):
    if d is not None: p.d=p.d.copy(); p.d[k]=d
    if nd is not None: p.nd=p.nd.copy(); p.nd[k]=nd
    return p
def targa(p,y,z,davanti,x=0,l=.52,incl=0,nodo='corpo'):
    h=l*.2115; s=-1 if davanti else 1; a=math.radians(incl); up=np.array([0,-s*math.sin(a),math.cos(a)]); c=np.array([x,y,z]); X=np.array([1.,0,0])*(1 if davanti else -1); n=np.cross(X,up); P=[c+X*u*l/2+up*w*h/2 for u,w in((-1,-1),(1,-1),(1,1),(-1,1))]; D=[q-n*.018 for q in P]
    uv=np.array([[[0,0],[1,0],[1,1]],[[0,0],[1,1],[0,1]]],float); f=nuovo(p,P,[(0,1,2),(0,2,3)],'targa',nodo,30,uv); b=nuovo(p,P+D,quadri([(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)]),'plastica',nodo,30); return unisci([f,b])
def volante(p,c,incl,r=.185):
    """volante a tre razze, asse inclinato; c = centro"""
    R=np.array(Matrix.Rotation(math.radians(incl),3,'X')); via=[(math.cos(a)*r,0,math.sin(a)*r) for a in np.arange(28)*2*math.pi/28]; L=[tubo(p,via,cerchio(.0135,7),'plastica','volante',True,60,(0,1,0))]
    for a in (0,math.pi,-math.pi/2): e=(math.cos(a),0,math.sin(a)); L.append(tubo(p,[(e[0]*.03,.028,e[2]*.03),(e[0]*.10,.018,e[2]*.10),(e[0]*(r-.004),0,e[2]*(r-.004))],[(-.016,-.004),(.016,-.004),(.016,.004),(-.016,.004)],'plastica','volante',ang=40,su=(0,1,0)))
    via=[(0,y,0) for y in(-.0,.012,.05)]; L.append(tubo(p,via,[cerchio(.045,14),cerchio(.055,14),cerchio(.05,14)],'plastica','volante',ang=50)); L.append(tubo(p,[(0,.04,0),(0,.30,0)],cerchio(.022,8),'plastica','volante'))
    q=unisci(L); g_=np.array([-1,-1,1.]); q.v=(q.v*g_)@R.T+np.array(c); q.nn=(q.nn*g_)@R.T; return q   # piantone in avanti, corona verso chi guida
def capote(p,via,l,h,dest='capote'):
    """capote ripiegata: fascio di pieghe lungo una via"""
    n=len(via); m=22; sez=[]
    for i in range(n):
        t=abs(i/(n-1)*2-1); k=1-.45*max(0,(t-.80)/.20)**2; S=[]
        for j in range(m):
            a=2*math.pi*j/m; c,s=math.cos(a),math.sin(a); r=1+.055*math.sin(a*7+.6*math.sin(i*.9)); x=l/2*np.sign(c)*abs(c)**.72*r; z=h/2*np.sign(s)*abs(s)**.62*r; S.append((x*k,z*k))
        sez.append(S)
    return tubo(p,via,sez,dest,ang=48)
IMG={}
exec(open(os.path.join(os.path.dirname(__file__),'mezzi_tabella.py'),encoding='utf8').read())

def esporta(nome,p,C,A,meta,origini,immv=None,vern=None):
    """dai pezzi ai nodi: uv nell'atlante, luce ambiente nei vertici, oggetti e GLB"""
    n=len(p.f); uv=p.uv.copy(); mat=np.full(n,'dettagli',object)
    for d in np.unique(p.d.astype(str)):
        k=p.d==d
        if d=='vernice':
            mat[k]='vernice'
            if immv is None: uv[k]=0
            continue
        if d=='vetro': mat[k]='vetro'; uv[k]=0; continue
        b,_,x=d.partition(':')
        if b in('luci_ant','luci_post','lampeggiante'): mat[k]=b
        if (x and x not in PIASTRE) or b=='targa':
            u=uv[k]; f=np.floor(u.min(1,keepdims=True)+1e-4) if x else 0; u=np.clip(u-f,0,1); uv[k]=A.uv(x or b,u)
        elif b in('luci_ant','luci_post','freccia','lampeggiante'):
            t={'luci_ant':'faro','luci_post':'stop','freccia':'freccia','lampeggiante':'extra'}[b]; t=x or t
            for c in np.unique(p.cp[k]):
                j=k&(p.cp==c); q=p.v[p.f[j]]; lo,hi=q.reshape(-1,3).min(0),q.reshape(-1,3).max(0); w=np.maximum(hi-lo,1e-4); uv[j]=A.uv(t,np.stack([(q[...,0]-lo[0])/w[0],(q[...,2]-lo[2])/w[2]],-1))
        else: X,Y,_,_=A.r[b]; uv[k]=(X/A.w,1-Y/A.h)
    # luce ambiente: i pezzi mobili si calcolano da soli, il resto insieme
    col=np.ones((n,3))
    for g in (('ruota_as','ruota_ad','ruota_ps','ruota_pd','ruota_a','ruota_p','ruota'),):
        for nd in g:
            k=p.nd==nd
            if k.any(): col[k]=1-.75*raggi(p.prendi(k),np.ones(k.sum(),bool),16,.3,False)
    k=~np.isin(p.nd,('ruota_as','ruota_ad','ruota_ps','ruota_pd','ruota_a','ruota_p','ruota')); q=p.prendi(k); q=q if C.get('buio',1) else q; s=q.d!='vetro'; r=np.zeros((k.sum(),3)); r[s]=raggi(q,s,C.get('raggi',24),.75); pe=np.where(q.d=='vernice',.62,.88)[:,None]; col[k]=1-pe*r
    # materiali
    ic=scrivi('dettagli_c',A.c,True); im=scrivi('dettagli_a',A.m,False); M={}
    def mate(n):
        if n in M: return M[n]
        if n=='vernice': m=tinta('vernice',(1,1,1) if immv is not None else (.9,.9,.9),*(vern or (.0,.24)))
        elif n=='vetro': m=tinta('vetro',(.012,.016,.018),0,.04,.38); m.use_backface_culling=False
        else: m=tinta(n,(1,1,1))
        nt=m.node_tree; b=nt.nodes['Principled BSDF']
        def tex(i): t=nt.nodes.new('ShaderNodeTexImage'); t.image=i; return t
        if n=='vernice' and immv is not None:
            nt.links.new(tex(immv['c']).outputs[0],b.inputs['Base Color'])
            if 'n' in immv: k=nt.nodes.new('ShaderNodeNormalMap'); k.inputs['Strength'].default_value=immv.get('f',1); nt.links.new(tex(immv['n']).outputs[0],k.inputs['Color']); nt.links.new(k.outputs[0],b.inputs['Normal'])
        elif n!='vernice' and n!='vetro':
            nt.links.new(tex(ic).outputs[0],b.inputs['Base Color']); s=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tex(im).outputs[0],s.inputs[0]); nt.links.new(s.outputs[1],b.inputs['Roughness']); nt.links.new(s.outputs[2],b.inputs['Metallic'])
        M[n]=m; return m
    S=bpy.context.scene.collection
    def fai(nm,P,o,uvv,cc,mm,dati=None):
        """nodo con origine o=(posizione, matrice 3x3)"""
        c,Rm=np.array(o[0],float),np.array(o[1],float) if len(o)>1 else np.eye(3); v=(P.v-c)@Rm; nn=P.nn@Rm
        q=np.round(np.concatenate([v[P.f].reshape(-1,3)*1e5],1)).astype(np.int64); u,ix,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); f=inv.reshape(-1,3); ok=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2]); _,pri=np.unique(np.sort(f,1)*1,axis=0,return_index=True); 
        me=bpy.data.meshes.new(nm); me.from_pydata((v[P.f].reshape(-1,3)[ix]).tolist(),[],f[ok].tolist()); us=[x for x in('vernice','dettagli','vetro','luci_ant','luci_post','lampeggiante') if (mm[ok]==x).any()]
        for x in us: me.materials.append(mate(x))
        me.polygons.foreach_set('material_index',np.array([us.index(x) for x in mm[ok]])); me.polygons.foreach_set('use_smooth',np.ones(ok.sum(),bool)); l=me.uv_layers.new(name='UVMap'); l.uv.foreach_set('vector',uvv[ok].ravel().astype(np.float32)); a=me.color_attributes.new('Color','FLOAT_COLOR','CORNER'); k=np.ones((ok.sum()*3,4),np.float32); k[:,:3]=cc[ok].reshape(-1,1); a.data.foreach_set('color',k.ravel()); me.color_attributes.active_color=a; me.color_attributes.render_color_index=0
        me.update(); me.normals_split_custom_set(nn[ok].reshape(-1,3).tolist()); return me
    def nodo(nm,me,o,padre=None):
        x=bpy.data.objects.new(nm,me); S.objects.link(x); mw=Matrix.Translation(o[0])@(Matrix(o[1]).to_4x4() if len(o)>1 else Matrix()); x.matrix_world=mw
        if padre: x.parent=padre; x.matrix_parent_inverse=padre.matrix_world.inverted(); x.matrix_basis=mw; bpy.context.view_layer.update(); w=x.matrix_world.copy(); x.matrix_parent_inverse=Matrix(); x.matrix_basis=padre.matrix_world.inverted()@w
        return x
    vicino=bpy.data.objects.new('vicino',None); S.objects.link(vicino); tri=0; ch=0; N={}
    for nd in ['carrozzeria','porta_as','porta_ad','volante','sterzo','cavalletto','lampeggianti','carico','ruota_a','ruota_p']:
        k=p.nd==('corpo' if nd=='carrozzeria' else nd)
        o=origini.get(nd,((0,0,0),))
        if not k.any():
            if nd in origini: N[nd]=nodo(nd,None,o,vicino)
            continue
        me=fai(nd,p.prendi(k),o,uv[k],col[k],mat[k]); N[nd]=nodo(nd,me,o,N['sterzo'] if nd=='ruota_a' and 'sterzo' in N else vicino); tri+=len(me.polygons); ch+=len(me.materials)
    k=p.nd=='ruota'
    if k.any():
        me=fai('ruota',p.prendi(k),(origini['ruota'],),uv[k],col[k],mat[k])
        for s in ('as','ad','ps','pd'):
            if 'ruota_'+s not in origini: continue
            e=nodo('ruota_'+s,None,(origini['ruota_'+s],),vicino); x=bpy.data.objects.new('gomma_'+s,me); S.objects.link(x); x.parent=e; tri+=len(me.polygons); ch+=len(me.materials)
            if s[1]=='d': x.rotation_euler=(0,0,math.pi)
    # lontano: pelle esterna ridotta, ruote semplici, due soli materiali
    q=p.prendi(np.isin(p.nd,('corpo','porta_as','porta_ad','sterzo','lampeggianti'))&~np.isin(p.d,INT+('fondo','volante'))); kq=np.array([not str(d).startswith('int:') for d in q.d]); q=q.prendi(kq); q.d=q.d.copy(); q.nd=np.full(len(q.f),'corpo',object); q.ob=np.zeros(len(q.f),int); q.d[q.d=='vetro']='vetroscuro'
    C2=np.unique(q.cp); 
    sz={c:np.linalg.norm(np.ptp(q.v[q.f[q.cp==c]].reshape(-1,3),axis=0)) for c in C2}; lm=C.get('lontmin',.12); big=np.array([sz[c]>lm or c==-1 for c in q.cp]); q=sagoma(q.prendi(big),C.get('lonttri',1200),C.get('cuci',.006),doppi=C.get('doppi',False))
    if C.get('tipo')!='moto':
        L=[q]
        for s in ('as','ad','ps','pd'):
            c=origini.get('ruota_'+s)
            if c is None: continue
            r,w=meta['raggioRuota'],meta['larghezzaRuota']/2; e=1 if s[1]=='s' else -1; V=[(c[0]+x*w,c[1]+math.cos(a)*r*z,c[2]+math.sin(a)*r*z) for x,z in((-e,1),(e,1),(e*.96,.66)) for a in np.arange(12)*math.pi/6]; F=quadri([(i*12+j,i*12+(j+1)%12,(i+1)*12+(j+1)%12,(i+1)*12+j) for i in(0,) for j in range(12)]+[(12+j,12+(j+1)%12,24+(j+1)%12,24+j) for j in range(12)]); F=F if e>0 else [t[::-1] for t in F]; L.append(nuovo(p,V,F,'gomma',ang=30)); D=[(24,24+j,24+j+1) for j in range(1,11)]; D=D if e>0 else [t[::-1] for t in D]; L.append(nuovo(p,V,D,'cerchio',ang=30))
        q=unisci(L)
    else:
        L=[q]
        for s in ('ruota_a','ruota_p'):
            k=p.nd==s
            if k.any(): z=p.prendi(k); z.nd=np.full(len(z.f),'corpo',object); z.ob=np.zeros(len(z.f),int); L.append(semplifica(z,np.ones(len(z.f),bool),min(1,250/len(z.f)),50))
        q=unisci(L)
    u2=q.uv.copy(); m2=np.full(len(q.f),'dettagli',object)
    for d in np.unique(q.d.astype(str)):
        k=q.d==d; b,_,x=d.partition(':')
        if d=='vernice': m2[k]='vernice'
        elif (x and x not in PIASTRE) or b=='targa': u=q.uv[k]; f=np.floor(u.min(1,keepdims=True)+1e-4) if x else 0; u2[k]=A.uv(x or b,np.clip(u-f,0,1))
        else: t={'luci_ant':'bianco','luci_post':'rosso','freccia':'arancio','lampeggiante':'extra'}.get(b,b); X,Y,_,_=A.r[t]; u2[k]=(X/A.w,1-Y/A.h)
    s=np.ones(len(q.f),bool); cl=1-.6*raggi(q,s,12,.75); me=fai('lontano',q,((0,0,0),),u2,cl,m2); lt=len(me.polygons); L0=bpy.data.objects.new('lontano',None); S.objects.link(L0); x=bpy.data.objects.new('sagoma',me); S.objects.link(x); x.parent=L0
    meta['vicino']={'triangoli':tri,'chiamate':ch}; meta['lontano']={'triangoli':lt,'chiamate':len(me.materials)}
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{nome}.glb',export_format='GLB',export_yup=True,export_apply=False,export_vertex_color='ACTIVE',export_animations=False,export_skins=False,export_morph=False,export_image_format='AUTO')
    json.dump(meta,open(f'{OUT}/{nome}.json','w'),ensure_ascii=False); print('FATTO',nome,'tri',tri,'chiamate',ch,'lontano',lt,{k:int((p.nd==k).sum()) for k in np.unique(p.nd.astype(str))},{k:int((p.d==k).sum()) for k in np.unique(p.d.astype(str))})
g=lambda v:[round(float(v[0]),3),round(float(v[2]),3),round(-float(v[1]),3)]   # Blender -> gioco

def auto(nome,C):
    bpy.ops.wm.read_factory_settings(use_empty=True); IM=immagini(C['uid']); IMG.update(IM); IMG.update({k:v for u in C.get('altri',[]) for k,v in immagini(u).items()}); IM=IMG; p=carica(C['uid'],C.get('giro',0),C['L']); p=regole(p,C['R'])
    if 'larga' in C: p.v=p.v*[C['larga'],1,C.get('alta',1)]
    A=Atlante(1024,C.get('alto',1024),C.get('campioni',{}))
    for n,q in C.get('tex',{}).items(): i=IM[n]; b=i['base']; b=C['ritocca'][n](b.copy()) if n in C.get('ritocca',{}) else b; A.metti(n,b,i['mr'] if 'mr' in i and C.get('mr',1) else C.get('mrtex',{}).get(n,(0,.6)),q)
    immv=None
    if C.get('vtex'): immv=C['vtex'](IM)
    if 'prima' in C: p=C['prima'](p)
    for sel,r in C.get('riduci',[]): p=semplifica(p,sel(p),r,C.get('ang',42))
    # ruote: quattro gruppi per quadrante, se ne tiene uno solo ripetuto
    k=p.nd=='ruota'; R={}; c=p.v[p.f].mean(1); my=(c[k,1].min()+c[k,1].max())/2
    for s,q in (('as',(c[:,0]>0)&(c[:,1]<my)),('ad',(c[:,0]<0)&(c[:,1]<my)),('ps',(c[:,0]>0)&(c[:,1]>=my)),('pd',(c[:,0]<0)&(c[:,1]>=my))):
        j=k&q
        if j.any(): z=p.v[p.f[j]].reshape(-1,3); R[s]=(j,z.min(0),z.max(0))
    mod=C.get('ruota','ps'); lo,hi=R[mod][1:]; r=max(hi[1]-lo[1],hi[2]-lo[2])/2; P={}
    for s,(j,a,b) in R.items(): P[s]=[(a[0]+b[0])/2,(a[1]+b[1])/2,r]
    for a,b in (('as','ad'),('ps','pd')): x=(abs(P[a][0])+abs(P[b][0]))/2+C.get('largo',0); y=(P[a][1]+P[b][1])/2; P[a]=[x,y,r]; P[b]=[-x,y,r]
    dz=lo[2]; tieni=~k|R[mod][0]; p=p.prendi(tieni); passo=P['ps'][1]-P['as'][1]; m0=(P['ps'][1]+P['as'][1])/2
    if mod[1]=='d': k=p.nd=='ruota'; q=p.prendi(k); q.v=q.v*[-1,-1,1]; q.nn=q.nn*[-1,-1,1]; q.v=q.v-[0,-2*P[mod][1],0]; P0=[-P[mod][0],P[mod][1],r+dz]; p=unisci([p.prendi(~k),q])
    else: P0=[P[mod][0],P[mod][1],r+dz]
    if 'liscia' in C: p=ammorbidisci(p,p.d=='vernice',*C['liscia'])
    if C.get('porta'): p=tagliaporta(p,C['porta'],C.get('xest',.45),C.get('xint',.66),INT)
    est=lambda p:np.isin(p.d,('vernice',)); L=[p]; b=C.get('bordo',.07)
    for s,e in (('porta_as',1),('porta_ad',-1)):
        a=est(p)&(p.nd==s)
        if not b or not a.any(): continue
        dx=np.array([-e*b,0,0]); B=bordi(p,a,est(p)&(p.nd=='corpo')) if C.get('porta') else libero(p,a)
        if C.get('bordofin') : B=[l for l in B if C['bordofin'](l[0]) and C['bordofin'](l[1])]
        cz=C.get('cintura',.9)+.03; alti=[l for l in B if min(l[0][2],l[1][2])>cz]; B=[l for l in B if min(l[0][2],l[1][2])<=cz]   # sui montanti, sottili, il risvolto e' corto
        for g_,d_ in((B,dx),(alti,dx*.22)): L+=[risvolto(p,g_,d_,'vernice',s),risvolto(p,g_,d_,'vernice','corpo',True)]
    p=unisci(L)
    if 'dopo' in C: p=C['dopo'](p)
    sp=np.array([0,-m0,0]); p.v=p.v+sp; O={'ruota':np.array(P0)+sp,'carrozzeria':((0,0,0),)}
    for s in P: O['ruota_'+s]=np.array(P[s])+sp
    H=p.v[np.unique(p.f)]; k=np.isin(p.nd,('corpo','porta_as','porta_ad'))&~np.isin(p.d,('specchio',)); vis=p.v[p.f[k]].reshape(-1,3); ve=p.v[p.f[p.d=='vernice']].reshape(-1,3); W=np.percentile(np.abs(ve[:,0]),99.5)
    for s,e in (('porta_as',1),('porta_ad',-1)):
        k=(p.nd==s)&(p.d=='vernice')
        if k.any(): z=p.v[p.f[k]].reshape(-1,3); y=np.percentile(z[:,1],1); w=z[np.abs(z[:,1]-y)<.12]; O[s]=((e*(np.percentile(np.abs(w[:,0]),90)-.035),y+.015,(z[:,2].min()+min(1,z[:,2].max()))/2),)
    # volante
    k=p.nd=='volante'
    if C.get('volante') and not isinstance(C['volante'],dict): c,inc=C['volante']; c=np.array(c)+sp; inc=abs(inc); p=unisci([p.prendi(~k),volante(p,c,inc,C.get('rvol',.185))])
    else: z=p.v[p.f[k]].reshape(-1,3); c=(z.min(0)+z.max(0))/2; u,_,vt=np.linalg.svd(np.unique(np.round(z-z.mean(0),4),axis=0),full_matrices=False); nn=vt[2]; nn=nn if nn[1]>0 else -nn; inc=math.degrees(math.atan2(-nn[2]*-1,nn[1])); c[0]=np.median([z[:,0].min(),z[:,0].max()])
    if 'incvol' in C:   # il volante del modello e' fuso col piantone: conta solo la corona
        inc=C['incvol']; z=p.v[p.f[p.nd=='volante']].reshape(-1,3); a=math.radians(inc); h=z@np.array([0,math.cos(a),math.sin(a)]); w=z[h>h.max()-.04]; c=(w.min(0)+w.max(0))/2
    O['volante']=((c[0],c[1],c[2]),np.array(Matrix.Rotation(math.radians(inc),3,'X')))
    # sedile del guidatore: raggio verso il basso dietro il volante
    from mathutils.bvhtree import BVHTree
    si=np.array([d in INT or str(d).startswith('int:') for d in p.d])&(p.nd=='corpo'); h=None; ys=c[1]+C.get('dsed',.50)
    if si.any(): B=BVHTree.FromPolygons(p.v.tolist(),p.f[si].tolist()); t=[B.ray_cast((c[0]+x,ys-.08+y,.95),(0,0,-1),.8)[0] for x in(-.06,0,.06) for y in(-.06,0,.06)]; t=[x.z for x in t if x is not None]; h=float(np.median(t)) if t else None
    h=(h if h and .15<h<.95 else .42)+.10; gu=[c[0],ys,h]
    luce=lambda t:[g(np.mean([p.v[p.f[k]].reshape(-1,3)],1)[0]) for e in(1,-1) for k in [np.array([str(d).startswith(t) for d in p.d])&(p.v[p.f].mean(1)[:,0]*e>.25)] if k.any()]
    y0,y1,z1=vis[:,1].min(),vis[:,1].max(),C.get('alto_m') or np.percentile(ve[:,2],99.9); zb=C.get('cintura',.95); ca=C.get('cabina',(-.45*passo,.55*passo))
    meta={'nome':C['nome'],'tipo':C.get('tipo','auto'),'rarita':C.get('rarita','comune'),'tinte':C.get('tinte',[]),'lunghezza':round(y1-y0,3),'larghezza':round(2*W,3),'altezza':round(z1,3),'passo':round(passo,3),'carreggiata':round(2*P['as'][0],3),'carreggiataDietro':round(2*P['ps'][0],3),'raggioRuota':round(r,3),'larghezzaRuota':round(float(hi[0]-lo[0]),3),'massa':C['massa'],'ruote':{s:g(O['ruota_'+s]) for s in P},'guidatore':g(gu),'passeggero':g([-gu[0],gu[1],gu[2]]),'volante':g(c),'inclinazioneVolante':round(math.radians(inc),3),'uscita':{'s':[round(W+.55,2),0,round(-ys+.15,2)],'d':[round(-W-.55,2),0,round(-ys+.15,2)]},'fari':luce('luci_ant'),'stop':luce('luci_post'),'scarico':g([C.get('scarico',(-.45,))[0],y1-.02,C.get('scarico',(0,.28))[1]]),'scatole':[{'c':[0,round((zb+.22)/2,3),round(-(y0+y1)/2,3)],'m':[round(W,3),round((zb-.22)/2,3),round((y1-y0)/2,3)]}]+([] if C.get('capote') else [{'c':[0,round((zb+z1)/2,3),round(-(ca[0]+ca[1])/2,3)],'m':[round(W*.82,3),round((z1-zb)/2,3),round((ca[1]-ca[0])/2,3)]}]),'capote':bool(C.get('capote')),'portaApre':{'as':-1.15,'ad':1.15}}
    esporta(nome,p,C,A,meta,O,immv,C.get('vern'))
if arg[0] in TAB: auto(arg[0],TAB[arg[0]])
elif arg[0] in DUE: DUE[arg[0]](arg[0])
