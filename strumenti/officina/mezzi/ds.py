import sys; sys.argv=['x','--','nulla']; sys.path.insert(0,'/home/user/chatbotai/game/strumenti/blender')
import mezzi_fai as M; np=M.np
C=M.TAB['sportiva']; vec=C['dopo']
def dopo(p):
    c=p.v[p.f].mean(1); k=(c[:,0]>.2)&(c[:,0]<.62)&(c[:,1]>-.85)&(c[:,1]<-.05)&(c[:,2]>.95)&(c[:,2]<1.25)
    for i in np.where(k)[0]:
        q=p.v[p.f[i]]; print('C',p.d[i],p.nd[i],p.cp[i],p.ob[i],c[i].round(2),np.ptp(q,0).round(2),p.nn[i].mean(0).round(1),(p.uv[i]*1024).round().astype(int).tolist())
    raise SystemExit
C['dopo']=dopo; M.auto('sportiva',C)
