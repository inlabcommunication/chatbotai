import sys; sys.path.insert(0,'/home/user/chatbotai/game/strumenti/mondo')
import importlib.util
src=open('/home/user/chatbotai/game/strumenti/mondo/ombre.py').read().split("if __name__=='__main__':")[0]; exec(src.replace('os.path.abspath(__file__)',"'/home/user/chatbotai/game/strumenti/mondo/x'"))
def profilo(az,sel):
    u=np.array([math.sin(az),-math.cos(az)]); R=[]
    for p in sel:
        c=np.array(p.exterior.coords)
        for a,b in zip(c[:-1],c[1:]):
            l=np.hypot(*(b-a)); 
            if l<8: continue
            t=(b-a)/l; nrm=np.array([t[1],-t[0]])
            if p.contains(Point(*((a+b)/2+nrm*.4))): nrm=-nrm
            if nrm@u<.85: continue
            for s in np.arange(2,l-2,2):
                q=a+t*s; P=q[None]+nrm[None]*np.arange(-1,12,.5)[:,None]
                if shapely.contains_xy(BU,P[4:16,0],P[4:16,1]).any(): continue
                R.append(camp(lum,P[:,0],P[:,1]))
    return np.median(R,0) if R else np.zeros(26),len(R)
for g in range(0,360,45):
    v,n=profilo(math.radians(g),blocchi[::4]); print(g,n,' '.join(f'{x:.2f}' for x in v))
