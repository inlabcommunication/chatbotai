# Le foto vere sopra la pianta vera: per leggere misure e posizioni (mai per copiare pixel nel gioco).
#   sopra  N[,N…] uscita.jpg                     disegna sulla foto i muri della pianta: "casa/muro" al centro, pallini rossi = "casa.vertice"
#   tara   N u=casa.vertice [u=casa.vertice …]   trova dove stava davvero la macchina foto: u = colonna (0-1440) dello spigolo nella foto; anche u,v=casa.vertice (v = riga 0-940, piede dello spigolo)
#   tara   … 720,640=452/2                      il piede del muro 2 della casa 452 nella colonna 720 sta alla riga 640 (utile dove gli spigoli non si vedono: dice quanto e' lontano il muro)
#   tara   42,43,44 42:955=458.3 44:1345=453.3 … piu' foto scattate dallo stesso punto insieme: molto piu' preciso, bastano pochi spigoli per foto
#   muro   N casa muro uscita.jpg [px]           la facciata raddrizzata, con righello in metri: x da sinistra, y dal pavimento del piano terra; se la casa ha gia' una scheda, sopra si vedono i pezzi montati (celeste = aperture, viola = balconi, giallo = fasce e pezzi)
# Le tarature stanno in strumenti/prove/tarature/NNN.json e valgono anche per confronto.mjs. Python: python3 -I (numpy scipy shapely pillow)
import sys,json,csv,math,os,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont
QUI=os.path.dirname(os.path.abspath(__file__)); FOTO=(os.environ.get('FOTO_VERE') or QUI+'/../../foto_utente').rstrip('/')+'/' # le foto dell'utente, fuori da git
TAR=QUI+'/../prove/tarature/'
D=json.load(open(QUI+'/pianta.json')); CASE={u['id']:u for u in D['case']}
try: # le misure scritte nelle schede valgono anche qui
    SCH=json.loads(subprocess.run(['node',QUI+'/schede_json.mjs'],capture_output=True,text=True,check=True,cwd=QUI+'/../..').stdout); NUOVE,SCH=SCH['nuove'],SCH['case']
    for k,v in SCH.items():
        if int(k) in CASE: CASE[int(k)].update({a:v[a] for a in('piani','pt','pi','par') if a in v})
except Exception as e: SCH={}; NUOVE=[]; print('schede non lette:',str(e)[:200])
T=D['terra']; TH=np.array(T['h'],float).reshape(T['nz'],T['nx'])/100
KX=111320*math.cos(math.radians(40.609)); KZ=110950; ALTA=2.05; W,H,TESTA=1440,940,104 # le foto hanno 90 gradi in verticale; la vista e' alta 940 punti in quasi tutte e 993 in 42-61 e 64-65 (li' se ne guardano i primi 940, ma il centro sta piu' in basso)
def terra(x,z):
    fx=min(max((x-T['x0'])/T['passo'],0),T['nx']-1.001); fz=min(max((z-T['z0'])/T['passo'],0),T['nz']-1.001); i,j=int(fx),int(fz); u,w=fx-i,fz-j
    return (TH[j,i]*(1-u)+TH[j,i+1]*u)*(1-w)+(TH[j+1,i]*(1-u)+TH[j+1,i+1]*u)*w
for N in NUOVE: # corpi che la carta non ha
    p=N['p']; n=len(p); A=sum(p[j][0]*p[(j+1)%n][1]-p[(j+1)%n][0]*p[j][1] for j in range(n)); y=N.get('y',max(terra(*q) for q in p)+.05); u=dict(dict(pt=3.4,pi=3.1,piani=1,par=.3),**{k:N[k] for k in('pt','pi','piani','par') if k in N},id=N['id'],p=p,k=N.get('k',[3]*n),giro=1 if A>0 else -1,y=y,ymin=y-1); u.update({a:v for a,v in SCH.get(str(N['id']),{}).items() if a in('piani','pt','pi','par')}); CASE[N['id']]=u; D['case'].append(u)
FOTO={}
for r in csv.DictReader(open(FOTO+'punti_foto.csv',encoding='utf-8-sig')):
    FOTO[int(r['foto'])]=dict(x=(float(r['lon'])-16.9765)*KX,z=-(float(r['lat'])-40.609)*KZ,a=float(r['direzione_gradi']) if r['direzione_gradi'] else 0,file=r['file'],titolo=r['titolo'])
ALTE={}
def alta(n):
    if n not in ALTE: ALTE[n]=Image.open(FOTO+''+FOTO[n]['file']).size[1]-TESTA
    return ALTE[n]
def aperta(n): return math.degrees(2*math.atan(W/alta(n))) # apertura orizzontale
def taratura(n):
    f=f'{TAR}{n:03d}.json'; return json.load(open(f)) if os.path.exists(f) else {}
class Camera:
    def __init__(s,n,k=None):
        q=FOTO[n]; k=taratura(n) if k is None else k; s.n=n; s.x=q['x']+k.get('dx',0); s.z=q['z']+k.get('dz',0); s.a=math.radians(q['a']+k.get('gira',0)); s.p=math.radians(k.get('su',0)); s.fov=math.radians(k.get('fov',aperta(n))); s.cy=alta(n)/2; s.y=terra(s.x,s.z)+k.get('h',ALTA)
        a,p=s.a,s.p; s.R=np.array([math.cos(a),0,math.sin(a)]); s.F=np.array([math.sin(a)*math.cos(p),math.sin(p),-math.cos(a)*math.cos(p)]); s.U=np.array([-math.sin(a)*math.sin(p),math.cos(p),math.cos(a)*math.sin(p)]); s.f=W/2/math.tan(s.fov/2); s.C=np.array([s.x,s.y,s.z])
    def proietta(s,x,y,z):
        d=np.stack([np.asarray(x,float)-s.x,np.asarray(y,float)-s.y,np.asarray(z,float)-s.z],-1); Z=d@s.F; Zs=np.where(Z>.05,Z,np.nan); return W/2+(d@s.R)/Zs*s.f, s.cy-(d@s.U)/Zs*s.f, Z
def apri(n): return Image.open(FOTO+''+FOTO[n]['file']).convert('RGB').crop((0,TESTA,W,TESTA+H))
def muri(u):
    n=len(u['p'])
    for j in range(n):
        if not u['k'][j]: continue
        a,b,i,k=u['p'][j],u['p'][(j+1)%n],j,(j+1)%n
        if u['giro']>0: a,b,i,k=b,a,k,i
        L=math.hypot(b[0]-a[0],b[1]-a[1])
        if L<.3: continue
        yield dict(j=j,a=a,b=b,va=i,vb=k,L=L,dx=(b[0]-a[0])/L,dz=(b[1]-a[1])/L,k=u['k'][j])
def quote(u): return u['y']+u['pt']+(u['piani']-1)*u['pi']
def vicine(c,R): return [u for u in D['case'] if min(math.hypot(p[0]-c.x,p[1]-c.z) for p in u['p'])<R]
def font(s,b=True):
    try: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
    except Exception: return ImageFont.load_default()
def coperto(c,x,z,seg,eps=.02):
    for (ax,az,bx,bz) in seg:
        rx,rz=x-c.x,z-c.z; sx,sz=bx-ax,bz-az; den=rx*sz-rz*sx
        if abs(den)<1e-9: continue
        t=((ax-c.x)*sz-(az-c.z)*sx)/den; q=((ax-c.x)*rz-(az-c.z)*rx)/den
        if 0<t<1-eps and 0<q<1: return True
    return False
def sopra(n,R=75):
    c=Camera(n); im=apri(n); g=ImageDraw.Draw(im,'RGBA'); L=vicine(c,R); seg=[(w['a'][0],w['a'][1],w['b'][0],w['b'][1]) for u in L for w in muri(u)]; fatti=[]; F1,F2=font(15),font(11)
    COL=[(255,60,60),(60,160,255),(255,190,0),(60,220,110),(230,90,255),(0,220,220)]
    for u in sorted(L,key=lambda u:-min(math.hypot(p[0]-c.x,p[1]-c.z) for p in u['p'])):
        col=COL[u['id']%6]; yg=quote(u); ya=yg+u['par']
        for w in muri(u):
            nx,nz=-w['dz'],w['dx']; mx,mz=(w['a'][0]+w['b'][0])/2,(w['a'][1]+w['b'][1])/2
            if (c.x-mx)*nx+(c.z-mz)*nz<=0: continue
            K=max(2,int(w['L']/.5)); xs=[w['a'][0]+w['dx']*w['L']*i/K for i in range(K+1)]; zs=[w['a'][1]+w['dz']*w['L']*i/K for i in range(K+1)]; ok=[not coperto(c,x+nx*.05,z+nz*.05,seg) for x,z in zip(xs,zs)]
            if not any(ok): continue
            ug,vg,Z=c.proietta(xs,[terra(x+nx*.4,z+nz*.4) for x,z in zip(xs,zs)],zs); ut,vt,_=c.proietta(xs,[yg]*(K+1),zs); ua,va,_=c.proietta(xs,[ya]*(K+1),zs)
            for i in range(K):
                if not(ok[i] and ok[i+1]) or Z[i]<=.05 or Z[i+1]<=.05: continue
                g.line([(ug[i],vg[i]),(ug[i+1],vg[i+1])],fill=(*col,230),width=2); g.line([(ut[i],vt[i]),(ut[i+1],vt[i+1])],fill=(*col,150),width=1); g.line([(ua[i],va[i]),(ua[i+1],va[i+1])],fill=(*col,230),width=2)
            for i,v in ((0,w['va']),(K,w['vb'])):
                if ok[i] and Z[i]>.05 and -50<ug[i]<W+50: g.line([(ug[i],vg[i]),(ua[i],va[i])],fill=(*col,230),width=2); fatti.append((ug[i],min(H-8,vg[i]),f"{u['id']}.{v}"))
            vis=[i for i in range(K+1) if ok[i] and Z[i]>.05 and 0<ug[i]<W]
            if vis: 
                i=vis[len(vis)//2]; t=f"{u['id']}/{w['j']}"; v=max(14,min(H-14,(vt[i]+vg[i])/2)); b=g.textbbox((ug[i],v),t,font=F1,anchor='mm'); g.rectangle((b[0]-3,b[1]-2,b[2]+3,b[3]+2),fill=(0,0,0,170)); g.text((ug[i],v),t,fill=(*col,255),font=F1,anchor='mm')
    visti=set()
    for x,y,t in fatti:
        if t in visti: continue
        visti.add(t); g.ellipse((x-3,y-3,x+3,y+3),fill=(255,0,0,255)); b=g.textbbox((x+4,y-7),t,font=F2); g.rectangle(b,fill=(255,255,255,200)); g.text((x+4,y-7),t,fill=(190,0,0),font=F2)
    for X in range(0,W,100): g.line([(X,0),(X,10)],fill=(255,255,255),width=2); g.text((X+3,0),str(X),fill=(255,255,255),font=F2)
    for Y in range(0,H,100): g.line([(0,Y),(10,Y)],fill=(255,255,255),width=2); g.text((12,Y-6),str(Y),fill=(255,255,255),font=F2)
    g.text((W/2,H-12),f"{n} {FOTO[n]['titolo']}  camera x {c.x:.1f} z {c.z:.1f} dir {math.degrees(c.a):.1f} su {math.degrees(c.p):.1f} fov {math.degrees(c.fov):.1f} {'TARATA' if taratura(n) else 'non tarata'}",fill=(255,255,0),font=F1,anchor='mm'); return im
def compagne(n): return [m for m in FOTO if abs(FOTO[m]['x']-FOTO[n]['x'])<.3 and abs(FOTO[m]['z']-FOTO[n]['z'])<.3] # scattate dallo stesso punto, girando la testa
def tara(foto,coppie): # foto = una o piu' dello stesso punto: posizione, giro e altezza sono gli stessi per tutte, cambia solo l'inclinazione
    from scipy.optimize import least_squares
    pt=[]
    for s in coppie:
        a,b=s.split('='); n=foto[0]
        if ':' in a: n,a=a.split(':'); n=int(n)
        if n not in foto: raise SystemExit(f'la foto {n} non e\' fra quelle da tarare')
        uv=[float(v) for v in a.split(',')]
        if '/' in b: casa,j=b.split('/'); w=next(w for w in muri(CASE[int(casa)]) if w['j']==int(j)); pt.append((n,uv[0],uv[1],w,None,s)); continue # piede del muro in quella colonna: vale solo la riga
        casa,v=b.split('.'); p=CASE[int(casa)]['p'][int(v)]; pt.append((n,uv[0],uv[1] if len(uv)>1 else None,p[0],p[1],s))
    # la direzione scritta e' quasi sempre esatta (1-2 gradi), la macchina di Google sta a circa 2 m
    m=len(foto); FOV=aperta(foto[0]); pri=np.array([0,0,0,FOV,ALTA]+[0]*m); sig=np.array([2,2,1.5,.7,.12]+[1.5]*m); K=lambda q,i:dict(dx=q[0],dz=q[1],gira=q[2],su=q[5+i],fov=q[3],h=q[4])
    def punto(c,u,x,z): # vertice della casa, oppure dove il raggio della colonna u tocca il muro
        if z is not None: return x,z
        w=x; dx=(u-W/2)/c.f; D=np.array([c.F[0]*1+c.R[0]*dx,c.F[2]*1+c.R[2]*dx]); A=np.array([[D[0],-w['dx']],[D[1],-w['dz']]])
        try: k=np.linalg.solve(A,np.array([w['a'][0]-c.x,w['a'][1]-c.z]))
        except np.linalg.LinAlgError: return w['a']
        return c.x+D[0]*k[0],c.z+D[1]*k[0]
    def res(q,tutto=True):
        C={n:Camera(n,K(q,i)) for i,n in enumerate(foto)}; r=[]
        for n,u,v,x,z,_ in pt:
            solo=z is None; x,z=punto(C[n],u,x,z); U,V,Z=C[n].proietta([x],[terra(x,z)+.1],[z]); solo or r.append((U[0]-u)/4 if Z[0]>.05 else 500)
            if v is not None: r.append((V[0]-v)/8 if Z[0]>.05 else 500)
        return np.array(r+list((q-pri)/sig)) if tutto else r
    mig=None
    for g0,f0 in [(g,f) for g in (-20,-8,0,8,20) for f in (FOV,)]:
        q0=pri.copy(); q0[2]=g0; q0[3]=f0; s=least_squares(res,q0,loss='soft_l1')
        if mig is None or s.cost<mig.cost: mig=s
    os.makedirs(TAR,exist_ok=True)
    for i,n in enumerate(foto): k={a:round(float(b),3) for a,b in K(mig.x,i).items()}; json.dump(k,open(f'{TAR}{n:03d}.json','w')); print('foto',n,k,'costo',round(mig.cost,2))
    altre=[a for a in compagne(foto[0]) if a not in foto and not os.path.exists(f'{TAR}{a:03d}.json')]
    for a in altre: json.dump({**{x:round(float(y),3) for x,y in K(mig.x,0).items()},'su':0,'da':foto[0]},open(f'{TAR}{a:03d}.json','w'))
    if altre: print('  stesso punto, stessa taratura (da controllare) anche per',altre)
    for n,u,v,x,z,s in pt:
        i=foto.index(n); c=Camera(n,K(mig.x,i)); x,z=punto(c,u,x,z); U,V,Z=c.proietta([x],[terra(x,z)+.1],[z]); print(' ',s,'-> scarto',round(float(U[0]-u),1),'px', '' if v is None else f'v {float(V[0]-v):.1f}')
def muro(n,casa,j,S=60):
    c=Camera(n); u=CASE[casa]; w=next(w for w in muri(u) if w['j']==j); nx,nz=-w['dz'],w['dx']; y0=min(terra(w['a'][0]+nx*.4,w['a'][1]+nz*.4),terra(w['b'][0]+nx*.4,w['b'][1]+nz*.4))-u['y']-.6; y1=quote(u)-u['y']+u['par']+3.5; m=1.5; S=min(S,int(2000/(w['L']+2*m)))
    xs=np.arange(-m,w['L']+m,1/S); ys=np.arange(y1,y0,-1/S); X,Y=np.meshgrid(xs,ys); uu,vv,Z=c.proietta(w['a'][0]+w['dx']*X,u['y']+Y,w['a'][1]+w['dz']*X); A=np.asarray(apri(n)).astype(float); ok=(Z>.05)&(uu>=0)&(uu<W-1)&(vv>=0)&(vv<H-1); uu=np.where(ok,uu,0); vv=np.where(ok,vv,0); i=uu.astype(int); k=vv.astype(int); fu=(uu-i)[...,None]; fv=(vv-k)[...,None]; B=(A[k,i]*(1-fu)+A[k,i+1]*fu)*(1-fv)+(A[k+1,i]*(1-fu)+A[k+1,i+1]*fu)*fv; B[~ok]=30
    im=Image.fromarray(B.astype('uint8')); g=ImageDraw.Draw(im,'RGBA'); F=font(13); px=lambda x:(x+m)*S; py=lambda y:(y1-y)*S
    for x in range(-1,int(w['L'])+2): g.line([(px(x),0),(px(x),im.height)],fill=(255,255,255,70 if x%5 else 150),width=1); g.text((px(x)+2,im.height-16),str(x),fill=(255,255,0),font=F)
    for y in range(int(y0),int(y1)+1): g.line([(0,py(y)),(im.width,py(y))],fill=(255,255,255,70),width=1); g.text((2,py(y)-14),str(y),fill=(255,255,0),font=F)
    for x in (0,w['L']): g.line([(px(x),0),(px(x),im.height)],fill=(255,0,0,220),width=2)
    for y,t in [(0,'pavimento terra')]+[(u['pt']+(q-1)*u['pi'],f'piano {q}') for q in range(1,u['piani'])]+[(quote(u)-u['y'],'gronda'),(quote(u)-u['y']+u['par'],'cima')]: g.line([(px(0),py(y)),(px(w['L']),py(y))],fill=(0,255,120,200),width=2); g.text((px(0)+4,py(y)+2),t,fill=(0,255,120),font=F)
    if str(casa) in SCH:
        try: Q=json.loads(subprocess.run(['node','strumenti/prove/schede.mjs','--json',str(casa)],capture_output=True,text=True,check=True,cwd=QUI+'/../..').stdout)['muri'].get(str(j),{})
        except Exception as e: Q={}; print('scheda non montata:',str(e)[:200])
        ret=lambda x0,x1,a,b,c,t='': (g.rectangle((px(x0),py(b),px(x1),py(a)),outline=c,width=2), t and g.text((px(x0)+3,py(b)+2),t,fill=c,font=font(11)))
        for f in Q.get('fori',[]): ret(f['x']-f['l']/2,f['x']+f['l']/2,f['y'],f['y']+f['h'],(0,240,255,255),next((m for m,x,y in Q['nomi'] if abs(x-f['x'])<.02 and abs(y-f['y'])<.02),'negozio' if f['locale'] else 'vano'))
        for b in Q.get('balconi',[]): ret(b['x0'],b['x1'],b['y']-b['sp'],b['y'],(255,60,255,255)); ret(b['x0'],b['x1'],b['y'],b['y']+.98,(255,60,255,120))
        for b in Q.get('fasce',[])+Q.get('tratti',[]): ret(b['x0'],b['x1'],b['y0'],b['y1'],(255,220,0,200))
        for q in Q.get('pezzi',[]): ret(q['x']-q['l']/2,q['x']+q['l']/2,q['y0'],q['y1'],(255,160,0,255),q['m'])
    g.text((6,4),f"foto {n}  casa {casa} muro {j}  L {w['L']:.2f}  piani {u['piani']} pt {u['pt']} pi {u['pi']} par {u['par']}  y {u['y']}",fill=(255,255,0),font=F); return im
if __name__=='__main__':
    c=sys.argv[1]
    if c=='sopra':
        L=[sopra(int(n)) for n in sys.argv[2].split(',')]; k=1 if len(L)==1 else 2; r=(len(L)+k-1)//k; o=Image.new('RGB',(W*k,H*r))
        for i,m in enumerate(L): o.paste(m,(i%k*W,i//k*H))
        o.save(sys.argv[3],quality=86)
    elif c=='tara': tara([int(n) for n in sys.argv[2].split(',')],sys.argv[3:])
    elif c=='muro': muro(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[6]) if len(sys.argv)>6 else 60).save(sys.argv[5],quality=88)
