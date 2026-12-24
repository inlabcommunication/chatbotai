# taratura con punti 3D anche in alto: camera comune a piu' foto, altezze incognite
import sys,json,math; import numpy as np; from scipy.optimize import least_squares
sys.argv=['x']; sys.path.insert(0,'/home/user/chatbotai/game/strumenti/mondo'); import foto_vere as f
def cam(n,k): return f.Camera(n,k)
def fit(foto,obs,var,prior=None,gira0=None):
    # foto: {gruppo:[n..]}  obs: [(n,u,v,lambda V:(x,y,z))]  v riga con testata (toglie 104). var:{nome:(iniziale,sigma)}
    nomi=list(var); G=list(foto); 
    def scomponi(p):
        V=dict(zip(nomi,p[:len(nomi)])); K={}; i=len(nomi)
        for g in G:
            dx,dz,fov,h=p[i:i+4]; i+=4
            for n in foto[g]: K[n]=dict(dx=dx,dz=dz,fov=fov*10,h=h,gira=p[i]*10,su=p[i+1]*10); i+=2
        return V,K
    p0=[var[n][0] for n in nomi]; s0=[var[n][1] for n in nomi]
    for g in G:
        p0+=[0,0,10.6,2.5]; s0+=[3,3,1.2,.06]
        for n in foto[g]: p0+=[(gira0 or {}).get(n,0)/10,0]; s0+=[.6,.12]
    p0=np.array(p0,float); s0=np.array(s0)
    def res(p):
        V,K=scomponi(p); C={n:cam(n,k) for n,k in K.items()}; r=[]
        for n,u,v,q in obs:
            P=q(V); a,b,Z=C[n].proietta(*P)
            if not np.isfinite(a): a=b=3000.
            if u is not None: r.append((float(a)-u)/6)
            if v is not None: r.append((float(b)-(v-104))/6)
        return np.array(r+list((p-p0)/s0))
    s=least_squares(res,p0,loss='soft_l1',x_scale=s0); V,K=scomponi(s.x); r=res(s.x)*6; i=0
    for n,u,v,q in obs:
        t=[]
        for w in (u,v):
            if w is not None: t.append(round(r[i],0)); i+=1
        print(n,u,v,'scarto',t,[round(float(c),1) for c in q(V)])
    print({k:round(float(v),2) for k,v in V.items()}); 
    for n,k in K.items(): k={a:round(float(b),3) for a,b in k.items()}; K[n]=k; c=cam(n,k); print(n,k,'cam',round(c.x,2),round(c.y,2),round(c.z,2))
    return V,K
def salva(K):
    for n,k in K.items(): json.dump(k,open(f.TAR+f'{n:03d}.json','w'))
def tang(n_,cx,cz,r,lato): # punto di tangenza del cilindro visto dalla camera
    pass
def raggio(n,K,u,v):
    c=cam(n,K[n]); d=c.F+c.R*((u-720)/c.f)+c.U*((470-(v-104))/c.f); return c.C,d
def supiano(n,K,u,v,a,b,s=0):
    # punto del pixel sul piano verticale che passa per a->b spostato di s verso l'esterno (d x su): (distanza da a, y, x, z)
    o,d=raggio(n,K,u,v); L=math.hypot(b[0]-a[0],b[1]-a[1]); t=np.array([(b[0]-a[0])/L,(b[1]-a[1])/L]); nn=np.array([-t[1],t[0]]); 
    q=np.array([o[0]-a[0],o[2]-a[1]]); e=np.array([d[0],d[2]]); k=(s-q@nn)/(e@nn); P=o+d*k; return round(float((P[[0,2]]-np.array(a))@t),2),round(float(P[1]),2),round(float(P[0]),2),round(float(P[2]),2)
def aquota(n,K,u,v,y):
    o,d=raggio(n,K,u,v); k=(y-o[1])/d[1]; P=o+d*k; return round(float(P[0]),2),round(float(P[2]),2)
