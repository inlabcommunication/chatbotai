from tara3d import *
NW,SW,NE=(40.6,15.2),(33.0,39.4),(66.5,9.9); cT=(60.9,11.)
Tb=cam
def tg(cam_,c,r,l): # tangenza a destra(+1)/sinistra(-1)
    d=math.hypot(c[0]-cam_[0],c[1]-cam_[1]); a=math.asin(min(.99,r/d)); b=math.atan2(c[0]-cam_[0],-(c[1]-cam_[1]))+l*a; L=math.sqrt(d*d-r*r); return cam_[0]+math.sin(b)*L,cam_[1]-math.cos(b)*L
c1=(28.7,10.); c2=(-8.4,18.9)
R=lambda v:(v['rx'],v['rz']); 
o=[(89,510,323,lambda v:(NW[0],v['yP'],NW[1])),(89,1048,462,lambda v:(SW[0],v['yS'],SW[1])),(89,1048,498,lambda v:(SW[0],v['yS']-v['f'],SW[1])),(89,221,457,lambda v:(NE[0],v['yN'],NE[1])),
(88,448,467,lambda v:(SW[0],v['yS'],SW[1])),(88,448,498,lambda v:(SW[0],v['yS']-v['f'],SW[1])),
(23,932,507,lambda v:(SW[0],v['yS'],SW[1])),(23,932,526,lambda v:(SW[0],v['yS']-v['f'],SW[1])),(23,693,None,lambda v:(NW[0],25,NW[1])),(23,655,512,lambda v:(NE[0],v['yN'],NE[1])),
(23,645,None,lambda v:(v['tx']-1.1,30,8.3)),(23,683,None,lambda v:(v['tx']-1.1,30,8.3+v['tl'])),(89,165,None,lambda v:(v['tx']-1.1,25,8.3)),(89,325,None,lambda v:(v['tx']-1.1,25,8.3+v['tl'])),(23,663,408,lambda v:(60,v['tH'],11)),
(89,910,608,lambda v:(lambda p:(p[0],v['yb'],p[1]))(tg(c1,R(v),v['r'],1))),(89,760,597,lambda v:(lambda p:(p[0],v['yb'],p[1]))(tg(c1,R(v),v['r'],-1))),(89,912,487,lambda v:(lambda p:(p[0],v['yt'],p[1]))(tg(c1,R(v),v['r'],1))),
(88,283,614,lambda v:(lambda p:(p[0],v['yb'],p[1]))(tg(c1,R(v),v['r'],1))),(88,283,480,lambda v:(lambda p:(p[0],v['yt'],p[1]))(tg(c1,R(v),v['r'],1))),
(23,875,583,lambda v:(lambda p:(p[0],v['yb'],p[1]))(tg(c2,R(v),v['r'],1))),(23,795,None,lambda v:(lambda p:(p[0],v['yb'],p[1]))(tg(c2,R(v),v['r'],-1)))]
V,K=fit({'a':[88,89],'b':[23]},o,dict(yP=(27,2),yS=(27,2),yN=(27,2),f=(1.8,.5),tx=(60.8,.6),tl=(6,1.5),tH=(44,5),rx=(41,2),rz=(29,3),r=(3.5,1),yb=(19.3,.4),yt=(24,1)))
json.dump(K,open('k_ros.json','w')); salva(K)
W=(NW,SW) # filo ovest
N=((66.5,9.9),NW)
print('filo ovest del bordo: dist da NW, y')
for n,v in {89:[(560,365),(560,440),(600,455),(700,390),(700,480),(760,487),(850,420)],88:[(0,277),(100,320),(200,365),(300,408),(0,415),(280,482)]}.items():
    for a in v: print(n,a,supiano(n,K,*a,*W))
print('filo nord: dist da NE')
for a in [(460,343),(350,393),(300,419)]: print(a,supiano(89,K,*a,*N))
print('oggetti a quota ',V['yb'])
yb=V['yb']
for n,L in {89:dict(pil_sx=(637,606),pil_dx=(665,606),vetr_sx=(665,600),vetr_dx=(760,597),murodx430=(430,612),gr1=(965,618),gr2=(700,608),panchina=(800,598)),23:dict(cilsx_s=(681,580),cilsx_d=(718,580),vet=(733,579)),}.items():
    for k,a in L.items(): print(n,k,[aquota(n,K,*a,y) for y in (yb,yb-.3)])
print('gradini')
for n,L in {88:[(300,617),(360,623),(490,618),(565,620),(0,655),(0,672),(0,710),(0,722),(290,712),(0,645)],89:[(965,618),(800,634),(1110,623),(740,660),(910,685),(1115,632),(370,655),(920,602),(1440,735)]}.items():
    for a in L: print(n,a,[aquota(n,K,*a,y) for y in (19.4,19.1,18.8)])
print('muretto strada, terreno 18.9')
for n,L in {88:[(0,880),(300,810),(550,760),(1085,680)],89:[(780,755),(1000,810),(1440,905)]}.items():
    for a in L: print(n,a,aquota(n,K,*a,18.9))
print('campanile'); T=((59.7,8.3),(59.7,14.3))
for n,L in {89:[(165,430),(252,430),(266,430),(325,390),(240,175),(281,175),(258,140),(255,155)],23:[(645,410),(683,410),(658,440),(668,440),(663,428),(663,447),(661,465),(661,540),(645,430)]}.items():
    for a in L: print(n,a,supiano(n,K,*a,*T))
