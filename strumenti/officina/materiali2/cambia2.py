def cambia(p,L):
    t=open(p).read()
    for a,b in L: assert t.count(a)==1,(t.count(a),a); t=t.replace(a,b)
    open(p,'w').write(t)
cambia('/opt/lavoro/materiali2/fai.py',[
 ("(.31, .27, .215), .72)","(.325, .27, .20), .8)"),("livella(c, .27), nsrc(i, 1.25), leggi(i, 'a', True), ruvido(i, .74)","livella(c, .30), nsrc(i, 1.25), leggi(i, 'a', True), ruvido(i, .74)"),
 ("(1.05, 1, .87), .62, 621, .010, (150, 134, 108)","(1.03, 1, .90), .42, 621, .010, (152, 138, 116)"),("(1.09, 1, .78), .5, 1.35)","(1.13, 1, .78), .5, 1.35)")])
cambia('app/mondo/strati.js',[
 ("['cementine', .8], ['padel_blu', 1]];","['cementine', .8], ['padel_blu', 1],\n  ['lastre', 3.2], ['masselli', 2], ['mattoncini', 2], ['cubetti', 1.7], ['conci', 2.2], ['mattoni', 1.8], ['piastre', 2.6]]; // aggiunti dalle foto vere: i primi quattro sono terra, conci mattoni piastre sono muri. Non ne entrano altri: 31 da 512 e' il massimo di una striscia WebP"),
 ("export const LONTANO","/** condizioni per lo shader: v = nome della variabile dello strato */\nexport const eMuro = v => `(abs(${v}-${(S.intonaco + S.pietra_liscia) / 2}.)<${(S.pietra_liscia - S.intonaco) / 2 + .5}||abs(${v}-${S.mattoni}.)<1.5)`, eTerra = v => `(abs(${v}-${(S.intonaco - 1) / 2}.)<${S.intonaco / 2}.||abs(${v}-${(S.lastre + S.cubetti) / 2})<2.)`;\nexport const LONTANO")])
