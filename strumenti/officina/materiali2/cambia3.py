import re
p='app/mondo/strati.js'; t=open(p).read(); i=t.index("export const eMuro"); j=t.index("export const LONTANO")
t=t[:i]+"const tra = (v, a, b) => `abs(${v}-${((a + b) / 2).toFixed(1)})<${((b - a) / 2 + .5).toFixed(1)}`;\nexport const eMuro = v => `(${tra(v, S.intonaco, S.pietra_liscia)}||${tra(v, S.conci, S.piastre)})`, eTerra = v => `(${tra(v, 0, S.roccia)}||${tra(v, S.lastre, S.cubetti)})`;\n"+t[j:]
open(p,'w').write(t)
p='app/mondo/materiale.js'; t=open(p).read()
def r(a,b,n=1):
    global t; assert t.count(a)==n,(t.count(a),a); t=t.replace(a,b)
r("import { STRATI, LONTANO, S }","import { STRATI, LONTANO, S, eMuro, eTerra }")
r("else if(vStr>${S.intonaco - .5} && vStr<${S.coppi - .5}){ // muri: sporco in basso, colature, scoloriture","else if(${eMuro('vStr')}){ // muri: sporco in basso, colature, scoloriture; pesi.x quota del suolo, pesi.y grado di sporco, pesi.z (facoltativo) 1 in cima al muro e 0 a terra")
r("(1.-smoothstep(.0,.35+pa.r*.9,h)); }","""(1.-smoothstep(.0,.35+pa.r*.9,h));
   float g=vPes.y; if(g>.004){ // muro vecchio: chiazze sbiadite, macchie grigie larghe, colature nere dall'alto, umido a terra
    vec2 w=vec2(u2.x*2.,vMondo.y); vec3 p1=texture(tP,w*vec2(.23,.047)+.17).rgb,p2=texture(tP,w*vec2(.62,.15)+vec2(.4,.7)).rgb; float ar=dot(c,vec3(.3,.55,.15));
    c=mix(c,vec3(1.04,1.02,.97)*max(ar,ar*.6+.2),g*.6*smoothstep(.36,.24,pa.r+(pb.b-.45)*.12));
    float gri=smoothstep(.40,.78,pa.r*.55+p1.r*.5),cola=clamp((.5-p1.g)*2.3+(.5-p2.g)*1.5,0.,1.)*(.3+.7*gri),cima=smoothstep(.62,1.02,vPes.z+(p1.r-.5)*.45+(.5-p1.g)*.35);
    c*=1.-g*clamp(gri*.38+cola*.75+cima*.62,0.,.8)*vec3(.93,.97,1.); c*=1.-g*vec3(.26,.30,.36)*(1.-smoothstep(.15+p1.r*.8,.6+p2.r*1.7,h)); } }""")
r("vStr<-.5?su*.45:vStr>=0.&&vStr<${S.intonaco - .5}?su:su*.6","vStr<-.5?su*.45:${eTerra('vStr')}?su:su*.6")
r("vStr>-.5&&vStr<${S.intonaco - .5}?gW*","${eTerra('vStr')}?gW*")
r("'paese_o'","'paese_p'"); open(p,'w').write(t)
