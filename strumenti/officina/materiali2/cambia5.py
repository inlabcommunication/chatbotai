p='app/mondo/materiale.js'; t=open(p).read()
def r(a,b):
    global t; assert t.count(a)==1,a; t=t.replace(a,b)
r("gri=smoothstep(.36,.74,","gri=smoothstep(.30,.66,"); r("clamp(gri*.34+(.5-pb.r)*.35+cola*.8+cima*.6,0.,.82)*vec3(.93,.97,1.)","clamp(gri*.46+(.5-pb.r)*.45+cola*.85+cima*.6,0.,.84)*vec3(1.,.98,.95)")
open(p,'w').write(t)
