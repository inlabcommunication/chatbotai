import sys; sys.path.insert(0,'/home/user/chatbotai/game/strumenti/blender')
from mezzi_base import *
bpy.ops.wm.read_factory_settings(use_empty=True)
for n,u,g,l in (('utilitaria','f57b',90,3.84),('cittadina','122a',90,3.8),('media','055f',90,4.2),('furgone','8a65',0,5),('suv','2866',90,4.34),('berlina','7fd6',90,4.66)):
    p=carica(u,g,l); print('##',n)
    for i in np.unique(p.ob):
        k=p.ob==i; q=p.v[p.f[k]].reshape(-1,3); print(re.sub('T188S|UCB|GEN4DR|_0$','~',p.nob[i])[:34],k.sum(),' '.join('%.2f:%.2f'%(x,y) for x,y in zip(q.min(0),q.max(0))))
