p='app/mondo/materiale.js'; t=open(p).read()
def r(a,b):
    global t; assert t.count(a)==1,a; t=t.replace(a,b)
r("gri=smoothstep(.30,.66,pa.r*.5+p1.r*.55),cola=clamp((.47-p1.g)*2.4+(.47-p2.g)*1.9,0.,1.)*(.35+.65*gri)","gri=smoothstep(.40,.72,pa.r*.62+p1.r*.42),cola=clamp((.46-p1.g)*2.2+(.46-p2.g)*1.6,0.,1.)*(.25+.75*gri)")
r("min(h*.085,.75)","min(h*.075,.62)"); r("clamp(gri*.46+(.5-pb.r)*.45+cola*.85+cima*.6,0.,.84)","clamp(gri*.36+(.47-pb.r)*.3+cola*.75+cima*.55,0.,.8)")
open(p,'w').write(t)
p='/opt/lavoro/materiali2/fai.py'; t=open(p).read(); r("2, .40, (1.04, 1, .90), .4, 311","2, .38, (1.03, 1, .925), .32, 311"); r(".33, .62, (1.0, 1, .97), .35, 1.45)",".33, .5, (1.0, 1, .985), .35, 1.45)"); r("(.55 + .45 * a), .33)","(.55 + .45 * a), .30)"); open(p,'w').write(t)
