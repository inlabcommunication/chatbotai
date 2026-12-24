from tara3d import *
D=(5.5,-513.4); t=np.array([5.2,2.1]); t/=np.linalg.norm(t); m=np.array([2.2,-4.5]); m/=np.linalg.norm(m); A=(-10.5,-524.5)
cc=lambda v:(D[0]-t[0]*v['L'],D[1]-t[1]*v['L']); ee=lambda v:(D[0]+m[0]*v['W'],D[1]+m[1]*v['W'])
o=[(90,803,308,lambda v:(D[0],v['hD'],D[1])),(91,1280,168,lambda v:(D[0],v['hD'],D[1])),(90,595,340,lambda v:(cc(v)[0],v['hC'],cc(v)[1])),(91,945,300,lambda v:(cc(v)[0],v['hC'],cc(v)[1])),
(91,1322,290,lambda v:(ee(v)[0],v['hE'],ee(v)[1])),(90,820,377,lambda v:(ee(v)[0],v['hE'],ee(v)[1])),
(90,370,412,lambda v:(A[0],v['hA'],A[1])),(91,748,438,lambda v:(A[0],v['hA'],A[1])),
(90,912,845,lambda v:(v['mx'],f.terra(v['mx'],v['mz']),v['mz'])),(90,912,642,lambda v:(v['mx'],v['hm2'],v['mz'])),
(90,340,577,lambda v:(v['sx'],v['Y'],v['sz'])),(91,722,575,lambda v:(v['sx'],v['Y'],v['sz'])),
(90,1017,None,lambda v:(v['cx']-v['cw'],60,-519.5)),(90,1140,None,lambda v:(v['cx']+v['cw'],60,-519.5))]
V,K=fit({'a':[90,91]},o,dict(hD=(64,3),hC=(64,3),hE=(64,3),hA=(63,3),mx=(2,1.5),mz=(-502,1.5),sx=(-3,1.5),sz=(-506,2),hm2=(56,1),Y=(56.7,.5),L=(5.6,1.5),W=(5,1.5),cx=(25.5,.4),cw=(2.5,.5)),gira0={90:4.3,91:2.8})
json.dump(K,open('k_mdg.json','w')); salva(K)
C=cc(V); E=ee(V); print('C',C,'E',E)
print('facciata (dist da C, y)')
for n,nome,u,v in [(90,'pann alto sx',738,333),(90,'pann alto basso',738,433),(90,'pann basso dx',805,440),(90,'zoccolo',745,545),(91,'pann sx alto',1146,250),(91,'pann sx basso',1146,383),(91,'pann dx alto',1278,196),(91,'pann dx basso',1278,355),(91,'base',1150,532),(91,'pavimento',1150,575),(91,'fondo pann basso',1210,375),(91,'fondo pann base',1210,530)]: print(nome,supiano(n,K,u,v,C,D))
B=(1.2,-517.9)
print('piano arretrato A-B: dist da A')
for n,nome,u,v in [(90,'palo sx piede',467,560),(90,'palo sx cima',463,378),(90,'colmo',540,268),(90,'travi dx',607,340),(90,'fine muro basso sx',370,412),(90,'fine muro basso dx',460,400),(90,'pannello dx',401,418),(90,'pannello giu',401,482),(90,'porta sx',510,462),(90,'porta giu',510,551),(90,'porta dx',575,551),(90,'architrave sx',482,372),(91,'palo',818,395),(91,'palo cima',818,400),(91,'colmo',885,272),(91,'secondo colmo',985,240),(91,'pann',795,497),(91,'porta',856,465),(91,'porta giu',856,552),(91,'porta dx',910,552)]: print(n,nome,supiano(n,K,u,v,A,B), 's-2.5:',supiano(n,K,u,v,A,B,-2.5)[:2])
print('campanile (z=-519.2 e -522)')
for nome,u,v in [('sx basso',1017,480),('dx basso',1140,455),('fessura sx',1058,300),('fess dx',1070,300),('cima sx',1017,120),('base sbalzo',1040,480),('base giu',1055,520),('base dx',1165,480),('campana giu',1030,240),('campana su',1030,190),('sommita dx',1140,104),('lam',1085,150)]: print(nome,supiano(90,K,u,v,(20,-519.2),(30,-519.2)),supiano(90,K,u,v,(20,-522),(30,-522))[:2])
print('terrazza: muro destro cima e piede')
for u,v in [(912,642),(1200,635),(1425,628)]: print(aquota(90,K,u,v,V['hm2']))
for u,v in [(912,845),(1200,805),(700,760),(543,705)]: print('piede',aquota(90,K,u,v,54.65))
for u,v in [(340,577),(543,577),(898,577)]: print('cima sx',aquota(90,K,u,v,V['Y']))
print('gradini 90 al bordo sx (x) riga->y,z con x=-4')
for v in (567,582,598,612,630,650,668,690,716,738): print(v,supiano(90,K,100 if 0 else 330,v,(-4,-500),(-4,-520)))
