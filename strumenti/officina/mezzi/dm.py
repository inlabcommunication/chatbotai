import sys, numpy as np; sys.argv=['x','--','nulla']; sys.path.insert(0,'/home/user/chatbotai/game/strumenti/blender')
import mezzi_fai as M
TAB=M.TAB
C=TAB['maggiolina']; vec=C['dopo']
def dopo(p):
    p=vec(p); c=p.v[p.f]
    for nd in('porta_as','corpo'):
      for d in np.unique(p.d.astype(str)):
        for ob in np.unique(p.ob):
            k=(p.nd==nd)&(p.d==d)&(p.ob==ob)&((c[:,:,0].max(1)>.55) if nd!='corpo' else (c[:,:,0].min(1)>.6)&(c[:,:,2].min(1)>.95)&(np.ptp(c[:,:,1],axis=1)>.4))
            if k.any(): q=c[k].reshape(-1,3); print('C',nd,d,ob,k.sum(),q.min(0).round(2),q.max(0).round(2))
    raise SystemExit
C['dopo']=dopo; M.auto('maggiolina',C)
