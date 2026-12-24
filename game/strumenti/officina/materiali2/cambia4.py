p='app/mondo/materiale.js'; t=open(p).read()
def r(a,b):
    global t; assert t.count(a)==1,a; t=t.replace(a,b)
r("pesi.z (facoltativo) 1 in cima al muro e 0 a terra","pesi.z (facoltativo) 1 dove nasce la colatura (cima del muro, sotto un davanzale) e 0 dove finisce")
i=t.index("    float gri="); j=t.index("c*=1.-g*vec3(.26,.30,.36)")
t=t[:i]+"""    float gri=smoothstep(.36,.74,pa.r*.5+p1.r*.55),cola=clamp((.47-p1.g)*2.4+(.47-p2.g)*1.9,0.,1.)*(.35+.65*gri),cima=smoothstep(.45,1.05,max(vPes.z,min(h*.085,.75))+(p1.r-.5)*.5+(.5-p1.g)*.3+(.5-p2.g)*.2);
    c*=1.-g*clamp(gri*.34+(.5-pb.r)*.35+cola*.8+cima*.6,0.,.82)*vec3(.93,.97,1.); """+t[j:]
open(p,'w').write(t)
p='/opt/lavoro/materiali2/fai.py'; t=open(p).read(); r("(.45, .19, .135), .72","(.41, .205, .155), .75"); open(p,'w').write(t)
p='/opt/lavoro/materiali2/prova.mjs'; t=open(p).read(); r("[[0,0],[.35,.0],[.7,1],[1,1]]","[[.35,0],[.7,.0],[1,0],[1,1]]"); r("vicino: [[-5, 1.7, 1], [-5, 0, -2]","vicino: [[4.5, 1.7, 1.2], [5.3, 0, -2]"); r("15.5, 0] };","15.5, 0], lastre: [[-7.5, 1.7, 1], [-7.5, .3, -4], 15.5, 0] };"); open(p,'w').write(t)
