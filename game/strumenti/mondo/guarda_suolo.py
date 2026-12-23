from guarda import *
fin,BU,PO=pickle.load(open(LAV+'suolo.pkl','rb')); COL=dict(asfalto=(60,60,70,170),basole=(240,200,120,170),marciapiede=(90,170,255,190),piazza=(255,235,170,190),cordolo=(255,255,255,255),vialetto=(255,150,60,200),sterrato=(170,110,60,200),prato=(60,190,60,150),cemento=(190,120,200,150),orto=(120,160,60,130),campo=(200,90,60,150))
def dis(d,P):
    for k,g in fin.items():
        for p in pezzi(g):
            d.polygon(P(p.exterior.coords),fill=COL[k]); [d.polygon(P(i.coords),fill=(0,0,0,0)) for i in p.interiors]
    for p in pezzi(BU): d.line(P(p.exterior.coords),fill=(255,40,40,255),width=1)
x0,z0,x1,z1,px,o=*map(float,sys.argv[1:6]),sys.argv[6]; tavola(x0,z0,x1,z1,px,o,dis)
