# Il cinghiale: stesse ossa e stessa pelle continua del cane, ma corpo a botte, gobba sulle spalle, muso lungo e zampe corte.
# $PY -I strumenti/mondo/cinghiale.py -> risorse/animali/cinghiale.json
import os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[0])))
import numpy as np, cane as Q
from cane import V, cono
N={'collo':(0,.455,.205),'testa':(0,.445,.335),'coda1':(0,.445,-.335),'coda2':(0,.375,-.355)}
Q.OSSA[:]=[(n,p,N.get(n,c)) for n,p,c in Q.OSSA]; Q.F.clear(); Q.LIM[:]=[(-.21,-.012,-.42),(.21,.66,.72)]
cono((0,.395,.170),.150,(0,.400,.020),.152,'petto',.05,.84)     # torace profondo
cono((0,.490,.145),.092,(0,.480,-.030),.090,'petto',.08,.72)    # gobba sulle spalle
cono((0,.375,.040),.148,(0,.400,-.140),.128,'corpo',.06,.88)    # pancia
cono((0,.420,-.120),.122,(0,.395,-.245),.100,'corpo',.06,.90)   # groppa che scende
cono((0,.440,.185),.128,(0,.440,.330),.100,'collo',.07,.84)     # collo corto e grosso
cono((0,.440,.345),.086,(0,.425,.440),.066,'testa',.04,.88)     # cranio a cuneo
cono((0,.412,.430),.060,(0,.362,.610),.034,'testa',.03,.88)     # muso lungo e dritto
cono((0,.368,.400),.058,(0,.338,.575),.024,'testa',.025,.86)    # mandibola
cono((0,.360,.622),.0315,(0,.358,.636),.0315,'testa',.006,1.12) # grifo
for x in (1,-1):
    s='s' if x>0 else 'd'
    cono((.046*x,.385,.375),.048,(.036*x,.375,.440),.034,'testa',.03)          # guancia
    cono((.028*x,.458,.425),.020,(.030*x,.452,.440),.015,'testa',.014)         # arcata sopra l'occhio
    cono((.046*x,.500,.345),.026,(.064*x,.545,.335),.019,'testa',.014,.62)     # orecchio dritto
    cono((.064*x,.545,.335),.019,(.074*x,.590,.340),.006,'testa',.008,.62)
    cono((.056*x,.405,.190),.084,(.066*x,.290,.168),.047,'spalla_'+s,.05)
    cono((.0665*x,.285,.166),.040,(.0655*x,.115,.182),.0205,'gomito_'+s,.02)
    cono((.0655*x,.110,.182),.0205,(.0655*x,.050,.194),.0175,'polso_'+s,.012)
    cono((.0655*x,.030,.196),.0215,(.0655*x,.016,.216),.0165,'polso_'+s,.010,1.05)
    cono((.052*x,.400,-.215),.098,(.070*x,.300,-.180),.060,'anca_'+s,.05,.92)
    cono((.070*x,.295,-.172),.050,(.0675*x,.165,-.285),.0225,'ginocchio_'+s,.024)
    cono((.0675*x,.160,-.290),.0215,(.0675*x,.050,-.262),.0170,'garretto_'+s,.012)
    cono((.0675*x,.028,-.256),.0205,(.0675*x,.015,-.234),.0160,'piede_'+s,.010,1.05)
cono((0,.440,-.330),.018,(0,.375,-.355),.0105,'coda1',.02)
cono((0,.375,-.355),.0105,(0,.270,-.352),.0135,'coda2',.008)
def colora(P,N):
    # x = chiaro della pancia, y = muso scuro, z = grifo nudo, w = zampe scure
    ch=np.clip(.35-N[:,1]*.5-(P[:,1]-.34)*2.6,0,1); muso=np.clip((P[:,2]-.45)/.10,0,1)*(P[:,1]>.28); z=((P[:,2]>.624)&(abs(P[:,1]-.36)<.05))*1.; piedi=np.clip((.24-P[:,1])/.12,0,1); return np.stack([ch,muso,z,piedi],1)
Q.IX.update({o[0]:i for i,o in enumerate(Q.OSSA)}); Q.scrive('cinghiale',(0,.436,.425),(.86,.18,.30),colora,(.0135,.027))
