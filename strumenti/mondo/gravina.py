"""Il ciglio della gravina lungo Via Antico Santuario. La carta ha un punto ogni 5 m e la parete a picco diventa una collina: qui si rifa' il ripiano della strada, il piazzale, la vecchia cava e il pianoro.
La parete di roccia vera e' il modello 'antico_santuario' (strumenti/blender/luoghi_antico_santuario.py), che usa queste stesse linee. Quote in metri sul mare."""
import numpy as np
from shapely.geometry import LineString,Polygon,Point
# parete alta, da sud a nord (la roccia sta a est): strada, vecchia cava dietro la chiesa, poi il lato nord
A=[(-243.5,-563),(-241,-583),(-235.6,-612),(-229.8,-638),(-224.6,-660),(-222,-676),(-221,-690),(-220,-698),(-214,-704.5),(-204,-707),(-182,-709),(-171,-716),(-169.5,-730),(-170.5,-745),(-190,-747.5),(-222,-749.5),(-231,-753),(-239,-758.5),(-246.5,-767),(-252.5,-777),(-257,-789),(-261,-800),(-265,-810)]
# gradone basso dietro la chiesa: sopra c'e' il piano della cava
B=[(-214,-704.5),(-213.5,-712),(-212.5,-722),(-213.5,-732),(-215.5,-742),(-222,-749.5)]
# ciglio verso la gravina
W=[(-256.5,-545),(-255,-560),(-252,-583),(-246.4,-612),(-243,-626),(-236.6,-660),(-234,-676),(-233.4,-690),(-234.5,-699),(-241,-707),(-248,-714),(-249.5,-728),(-250.5,-745),(-253,-755),(-258,-765),(-263,-777),(-267.5,-791),(-273,-812)]
# casupole della carta che sul posto non ci sono: il terreno sotto va richiuso, o resta il buco della pianta
VIA=[(-222,-698),(-222,-705),(-242,-717)]
CAVA=51.6+100; FONDO=7.6
_A,_B,_W=map(LineString,(A,B,W)); ROCCIA=Polygon(A+[(-120,-808),(-120,-563)]); PIT=Polygon(A[8:16]+B[::-1]); OVEST=Polygon(W+[(-420,-812),(-420,-545)])
liscio=lambda t:(lambda u:u*u*(3-2*u))(min(1,max(0,t)))
def strada(z): return 151.6-7.6*min(1,max(0,(-z-562)/158)) if z>-748 else 144+1.2*liscio((-748-z)/14) # scende piano fino al piazzale; oltre la chiesa l'orto e' un po' piu' su
def pianoro(x,z,h): # cima della roccia: la carta sbava, qui il pianoro resta alto attorno alla cava
    k=liscio((-z-700)/8)*liscio((x+232)/8); return max(h,163-1.6*max(0,x+165)-1.0*max(0,-z-754)) if k>.99 else h+(max(h,162.5)-h)*k
def rimodella(H,X0,Z0,S):
    H=H.copy(); O=H.copy()
    for j in range(int((-822-Z0)/S),int((-540-Z0)/S)+1):
        for i in range(int((-300-X0)/S),int((-140-X0)/S)+1):
            x,z=X0+i*S,Z0+j*S; p=Point(x,z); h0=O[j,i]; k=liscio((-z-556)/14)*liscio((z+815)/16)
            if k<=0: continue
            h=strada(z); da=p.distance(_A); s=_A.project(p); incava=_A.project(Point(A[8]))+3<s<_A.project(Point(A[15]))-3
            if ROCCIA.contains(p):
                if da>FONDO: n=pianoro(x,z,h0)
                else: n=CAVA if incava else h
            elif PIT.contains(p) and p.distance(_B)>FONDO: n=CAVA
            elif OVEST.contains(p):
                dw=p.distance(_W); n=h if dw<1.2 else min(h0,h-2.2-.62*(dw-1.2)) if dw<16 else h0
                if dw>10: n=n+(h0-n)*min(1,(dw-10)/12)
            else: n=h
            H[j,i]=h0+(n-h0)*k
    return H
