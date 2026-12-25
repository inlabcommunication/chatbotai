from tara3d import *
NE,NW,SE=(257.4,210.9),(232.4,215.5),(260.1,225.2)
w=np.array(NW)-np.array(NE); L=np.linalg.norm(w); w/=L; s=np.array(SE)-np.array(NE); s/=np.linalg.norm(s); print('L',L)
P=lambda v,a,b,y:(NE[0]+w[0]*a+s[0]*b,y,NE[1]+w[1]*a+s[1]*b)  # a verso ovest dal filo est, b verso sud dal filo nord
o=[(110,418,345,lambda v:P(v,0,0,v['H'])),(110,424,385,lambda v:P(v,0,0,v['H']-v['fa'])),(110,0,368,lambda v:P(v,0,v['z0'],v['H'])),(110,628,493,lambda v:P(v,L,0,v['H'])),
(110,378,620,lambda v:P(v,v['pa'],v['pb']+1.0,v['F'])),(110,424,618,lambda v:P(v,v['pa'],v['pb'],v['F'])),(110,444,None,lambda v:P(v,v['pa']+.7,v['pb'],v['F'])),
(110,464,625,lambda v:P(v,v['ra'],v['rb'],v['F'])),(110,505,624,lambda v:P(v,v['ra']+.9,v['rb'],v['F'])),
(110,205,621,lambda v:P(v,v['ra']+.6,v['d0']+v['dw'],v['F'])),(110,272,622,lambda v:P(v,v['ra']+.6,v['d0'],v['F'])),(110,240,545,lambda v:P(v,v['ra']+.6,v['d0']+v['dw']/2,v['F']+v['dh'])),
(110,28,622,lambda v:P(v,v['ra']+.6,14.4-v['rb']-.3,v['F'])),
(110,643,597,lambda v:P(v,L-.5,v['rb'],v['F']-.05)),(110,240,480,lambda v:P(v,v['ra']+.6,v['d0']+v['dw']/2,v['F']+v['wy']))]
V,K=fit({'a':[110]},o,dict(H=(15,1),fa=(.8,.3),F=(10.6,.4),z0=(16,4),pa=(1,.5),pb=(.6,.4),ra=(3,1.2),rb=(.6,.4),d0=(6,1.5),dw=(1.8,.3),dh=(2.2,.12),wy=(3.3,.4)))
json.dump(K,open('k_ev.json','w'))
a=P(0,V['ra']+.6,20,0); b=P(0,V['ra']+.6,0,0); a=(a[0],a[2]); b=(b[0],b[2])
print('facciata: distanza b dal filo nord')
Z=lambda c,r:(c/2,320+r/2)
for n,c,r in [('portaSx',395,605),('portaDx',545,450),('vano porta su',410,450),('fin1 sx',72,325),('fin1 giu',72,376),('fin1 dx',363,318),('fin2 sx',402,310),('fin2 dx',548,310),('fin3 sx',588,308),('fin3 dx',757,300),('fin3 giu',590,365),('scritta',380,415),('scritta dx',552,398),('soffitto',400,268),('soffitto sx',55,278),('pilrosso sx',52,600),('rigo lastra',150,400),('rigo2',150,447),('rigo3',150,495)]:
    q=supiano(110,K,*Z(c,r),a,b); print(n,round(20-q[0],2),q[1])
print('parete nord: a da filo est')
a=P(0,30,V['rb'],0); b=P(0,0,V['rb'],0); a=(a[0],a[2]); b=(b[0],b[2])
for n,c,r in [('pil1',928,610),('pil1b',1010,608),('pil2',1038,600),('pil2b',1078,597),('pil3',1078,597),('pil3b',1112,585),('pil4',1177,575),('pil5',1203,570),('pil5b',1222,565),('pil6',1257,560),('pil7',1285,555),('fine',1340,545),('top pil1',1000,240),('scossalina',1100,300)]:
    q=supiano(110,K,*Z(c,r),a,b); print(n,round(30-q[0],2),q[1])
F=V['F']
for n,c,r,y in [('ringh palo sx',78,640,F),('ringh 2',278,670,F),('rampa giu',888,735,F-1),('rampa sx',165,665,F-.4),('muretto cassetta',845,665,F-.5),('muretto dx',972,668,F-.5),('scala giu',0,755,F-1),('scala bordo',135,755,F-1),('bordo marciap',985,690,F-.6),('strada',300,775,F-1)]:
    q=aquota(110,K,*Z(c,r),y); r_=np.array(q)-np.array(NE); print(n,q,'a',round(float(r_@w),2),'b',round(float(r_@s),2),'terreno',round(float(f.terra(*q)),2))
salva(K)
