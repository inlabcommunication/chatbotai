# Il cane del paese: pelle continua ricavata da forme anatomiche fuse insieme, con le ossa per muoverlo. Niente cubi.
# $PY -I strumenti/mondo/cane.py -> risorse/animali/cane.json  (posizioni in mm, normali, tinta, due ossa per punto)
import json, math, os, sys, base64
import numpy as np
V=lambda *a: np.array(a,float)
# ossa: nome, padre, perno
OSSA=[('corpo',None,(0,.45,-.20)),('petto','corpo',(0,.46,.02)),('collo','petto',(0,.50,.26)),('testa','collo',(0,.635,.385)),('coda1','corpo',(0,.505,-.31)),('coda2','coda1',(0,.475,-.42))]
for s,x in (('s',.062),('d',-.062)):
    OSSA+=[('spalla_'+s,'petto',(x,.43,.20)),('gomito_'+s,'spalla_'+s,(x*1.05,.275,.165)),('polso_'+s,'gomito_'+s,(x*1.05,.095,.185)),
           ('anca_'+s,'corpo',(x*.95,.44,-.225)),('ginocchio_'+s,'anca_'+s,(x*1.12,.285,-.165)),('garretto_'+s,'ginocchio_'+s,(x*1.08,.155,-.292)),('piede_'+s,'garretto_'+s,(x*1.08,.04,-.262))]
IX={o[0]:i for i,o in enumerate(OSSA)}
# coni arrotondati: a, ra, b, rb, osso, raggio di fusione, schiacciamento x
F=[]
def cono(a,ra,b,rb,osso,k=.03,sx=1): F.append((V(*a),ra,V(*b),rb,osso,k,sx))
cono((0,.425,.165),.118,(0,.425,.06),.112,'petto',.05,.80)      # gabbia toracica
cono((0,.385,.20),.070,(0,.375,.08),.072,'petto',.05,.85)       # sterno
cono((0,.435,.03),.106,(0,.462,-.14),.074,'corpo',.05,.84)      # ventre che risale
cono((0,.470,-.12),.076,(0,.462,-.255),.084,'corpo',.05,.92)    # groppa
cono((0,.475,.235),.082,(0,.585,.345),.056,'collo',.05,.86)     # collo
cono((0,.640,.395),.055,(0,.652,.432),.052,'testa',.03,.98)     # cranio
cono((0,.628,.455),.040,(0,.612,.560),.0235,'testa',.022,.92)   # muso
cono((0,.606,.46),.030,(0,.594,.545),.0165,'testa',.016,.95)    # mandibola
cono((0,.622,.578),.0125,(0,.619,.584),.0115,'testa',.005,1.25) # tartufo
for x in (1,-1):
    cono((.026*x,.630,.44),.022,(.021*x,.622,.475),.018,'testa',.02)           # zigomo
    cono((.019*x,.673,.440),.0165,(.024*x,.668,.452),.0125,'testa',.012)       # arcata sopra l'occhio
    cono((.036*x,.688,.392),.018,(.064*x,.668,.402),.016,'testa',.012)         # attacco orecchio
    s='s' if x>0 else 'd'
    cono((.064*x,.668,.402),.0155,(.073*x,.606,.424),.0105,'testa',.008,.62)   # orecchio che pende
    cono((.050*x,.435,.205),.066,(.064*x,.300,.170),.034,'spalla_'+s,.035)     # spalla e braccio
    cono((.0655*x,.290,.166),.0315,(.0655*x,.115,.182),.0185,'gomito_'+s,.016)
    cono((.0655*x,.108,.182),.0190,(.0655*x,.050,.196),.0180,'polso_'+s,.012)
    cono((.0655*x,.024,.200),.0225,(.0655*x,.020,.228),.0190,'polso_'+s,.012,1.12)
    cono((.048*x,.440,-.225),.080,(.068*x,.310,-.180),.050,'anca_'+s,.04,.90)  # coscia
    cono((.070*x,.300,-.172),.044,(.0675*x,.165,-.285),.0205,'ginocchio_'+s,.02)
    cono((.0675*x,.160,-.290),.0200,(.0675*x,.050,-.262),.0165,'garretto_'+s,.012)
    cono((.0675*x,.024,-.252),.0215,(.0675*x,.019,-.222),.0185,'piede_'+s,.012,1.12)
cono((0,.500,-.300),.030,(0,.475,-.420),.0190,'coda1',.025)
cono((0,.475,-.420),.0190,(0,.500,-.545),.0085,'coda2',.012)
def d_cono(P,f):
    a,ra,b,rb,_,_,sx=f; Q=P.copy(); m=(a[0]+b[0])/2; Q[:,0]=m+(Q[:,0]-m)/sx
    ab=b-a; t=np.clip(((Q-a)@ab)/(ab@ab),0,1); return (np.linalg.norm(Q-(a+t[:,None]*ab),axis=1)-(ra+(rb-ra)*t))*min(1,sx)
def campo(P):
    D=None
    for f in F:
        d=d_cono(P,f)
        if D is None: D=d; continue
        k=f[5]; h=np.clip(.5+.5*(D-d)/k,0,1); D=D*(1-h)+d*h-k*h*(1-h)
    return D
LIM=[(-.15,-.012,-.58),(.15,.74,.62)]
def rete(h):
    lo=V(*LIM[0]); hi=V(*LIM[1]); n=np.ceil((hi-lo)/h).astype(int)+1
    ax=[lo[i]+np.arange(n[i])*h for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    D=np.concatenate([campo(G[i:i+200000]) for i in range(0,len(G),200000)]).reshape(n)
    # reti di superficie (surface nets): un punto per cella attraversata
    s=D<0; C=[(i,j,k) for i in (0,1) for j in (0,1) for k in (0,1)]; m=n-1
    tot=sum(s[i:i+m[0],j:j+m[1],k:k+m[2]].astype(int) for i,j,k in C); at=(tot>0)&(tot<8); I=np.argwhere(at); idx=-np.ones(m,int); idx[at]=np.arange(len(I))
    P=np.zeros((len(I),3)); W=np.zeros(len(I))
    for a in range(8):
        for ax_ in range(3):
            c=C[a]
            if c[ax_]: continue
            e=list(c); e[ax_]=1; va=D[tuple((I+c).T)]; vb=D[tuple((I+e).T)]; x=(va<0)!=(vb<0); t=np.where(x,va/np.where(x,va-vb,1),0); q=np.array(c,float)+0*I; q[:,ax_]=t; P[x]+=q[x]; W+=x
    P=lo+(I+P/W[:,None])*h; T=[]
    for ax_ in range(3):
        u,v=(ax_+1)%3,(ax_+2)%3; sl=[slice(None)]*3; a=s.take(range(0,n[ax_]-1),ax_); b=s.take(range(1,n[ax_]),ax_)
        for E in np.argwhere(a!=b):
            if E[u]<1 or E[v]<1 or E[u]>=m[u]+0 or E[v]>=m[v]+0: continue
            def g(du,dv):
                q=E.copy(); q[u]-=du; q[v]-=dv; return idx[tuple(q)]
            q=[g(1,1),g(0,1),g(0,0),g(1,0)]
            if min(q)<0: continue
            if not a[tuple(E)]: q=q[::-1]
            T+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    return P,np.array(T)
def norm(P,e=.0015):
    g=np.stack([campo(P+V(*(e*(i==j) for j in range(3))))-campo(P-V(*(e*(i==j) for j in range(3)))) for i in range(3)],1); return g/np.linalg.norm(g,axis=1)[:,None]
def pelle(P):
    B=np.stack([np.full(len(P),9.) for _ in OSSA],1)
    for f in F:
        d=d_cono(P,f); i=IX[f[4]]; B[:,i]=np.minimum(B[:,i],d)
    B=np.maximum(B-B.min(1)[:,None],0); w=np.exp(-(B/.013)**1.4); o=np.argsort(-w,1)[:,:3]; q=np.take_along_axis(w,o,1); q/=q.sum(1)[:,None]; return o,q
def tinta(P,N):
    # x = quanto e' chiaro sotto (0 dorso, 1 ventre), y = maschera scura del muso e delle zampe, z = 1 tartufo
    ch=np.clip(.5-N[:,1]*.55-(P[:,1]-.40)*2.2,0,1)*(P[:,1]>.0); muso=np.clip((P[:,2]-.50)/.06,0,1)*(P[:,1]>.55); z=(np.linalg.norm((P-V(0,.6205,.581))/V(1.25,1,1),axis=1)<.0145)*1.; piedi=np.clip((.10-P[:,1])/.07,0,1); return np.stack([ch,np.maximum(muso,0),z,piedi],1)
# l'occhio sta sulla pelle: si cerca lungo una retta che esce dal centro della testa
def scrive(nome,centro,verso,colora,passi=(.0128,.025)):
    d=V(*verso); d/=np.linalg.norm(d); t=np.linspace(0,.16,2401); c=V(*centro)+t[:,None]*d; occhio=c[np.argmax(campo(c)>0)]-d*.0052; print('occhio',occhio.round(4))
    fuori={'occhio':[round(float(v),4) for v in occhio],'ossa':[[n,-1 if p is None else IX[p],list(c)] for n,p,c in OSSA],'livelli':[]}
    for h in passi:
        P,T=rete(h); N=norm(P)
        for _ in range(2): P-=N*campo(P)[:,None]; N=norm(P)
        o,w=pelle(P); c=colora(P,N); b=lambda a,t: base64.b64encode(np.asarray(a).astype(t).tobytes()).decode()
        fuori['livelli'].append({'n':len(P),'p':b(np.round(P*10000),'<i2'),'v':b(np.round(N*127),'i1'),'o':b(o,'u1'),'w':b(np.round(w*255),'u1'),'c':b(np.round(c*255),'u1'),'i':b(T,'<u2')}); print('punti',len(P),'triangoli',len(T),'limiti',P.min(0).round(3),P.max(0).round(3))
    q=os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'../../risorse/animali'); os.makedirs(q,exist_ok=True); json.dump(fuori,open(q+'/'+nome+'.json','w'),separators=(',',':')); print(os.path.getsize(q+'/'+nome+'.json')//1024,'KB')
if __name__=='__main__': scrive('cane',(0,.648,.437),(.62,.17,.70),tinta)
