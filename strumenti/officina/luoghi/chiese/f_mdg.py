from tara3d import *
Y=56.7; C,D,E,A=(.3,-515.5),(5.5,-513.4),(7.7,-517.9),(-10.5,-524.5)
g=54.4
o=[(90,803,308,lambda v:(D[0],v['hD'],D[1])),(91,1280,168,lambda v:(D[0],v['hD'],D[1])),(90,595,340,lambda v:(C[0],v['hC'],C[1])),(91,945,300,lambda v:(C[0],v['hC'],C[1])),
(91,1322,290,lambda v:(E[0],v['hE'],E[1])),(90,820,377,lambda v:(E[0],v['hE'],E[1])),
(90,370,412,lambda v:(A[0],v['hA'],A[1])),(91,748,438,lambda v:(A[0],v['hA'],A[1])),
# muro di sostegno: spigolo e piede
(90,912,845,lambda v:(v['mx'],f.terra(v['mx'],v['mz']),v['mz'])),(90,912,642,lambda v:(v['mx'],v['hm2'],v['mz'])),
(90,340,577,lambda v:(v['sx'],v['Y'],v['sz'])),(91,722,575,lambda v:(v['sx'],v['Y'],v['sz'])),
(90,745,545,lambda v:(D[0]-1.9,v['Y'],D[1]-.8)),
(90,1017,None,lambda v:(22.2,60,-520)),(90,1140,None,lambda v:(28.8,60,-519)),
]
V,K=fit({'a':[90,91]},o,dict(hD=(66,3),hC=(65,3),hE=(65,3),hA=(62,3),mx=(2,1.5),mz=(-502,1.5),sx=(-3,1.5),sz=(-506,2),hm2=(56,1),Y=(56.7,.5)))
json.dump(K,open('k_mdg.json','w'))
