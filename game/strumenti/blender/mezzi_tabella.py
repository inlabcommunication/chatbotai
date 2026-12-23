# Tabella dei mezzi: per ognuno la fonte, le regole pezzo -> materiale/nodo e i lavori speciali. Letta da mezzi_fai.py. y negativa = davanti.
ROSSI=['#b01217','#8d0f14']; COMUNI=['#e9e8e4','#c9ccce','#8f9498','#3c4247','#17191c','#7d1519','#1f3b63','#5d7f97','#4b5a45','#c8b98f']
con=lambda **k:(lambda p:np.all([(np.array([bool(re.search(v,str(x))) for x in getattr(p,n)]) if n!='ob' else np.array([bool(re.search(v,x)) for x in p.nob]+[False])[p.ob]) for n,v in k.items()],0))

def magg_prima(p):
    c=p.v[p.f].mean(1); O=lambda n:np.array([x==n for x in p.nob])[p.ob]; Y=-.415; b=O('Object_27'); q4=O('Object_4')
    k=(b|q4)&(p.hi[p.cp][:,2]>1.35)                                   # fianchi, tetto, cornici: via tutto dietro il parabrezza e sopra la cintura
    p=taglia(p,k,(0,Y,1),(0,1,0)); O=lambda n:np.array([x==n for x in p.nob])[p.ob]; k=(O('Object_27')|O('Object_4'))&(p.hi[p.cp][:,2]>1.35)
    p=taglia(p,k&(p.v[p.f].mean(1)[:,1]>Y),(0,0,1.035),(0,0,1)); O=lambda n:np.array([x==n for x in p.nob])[p.ob]; c=p.v[p.f].mean(1); k=(O('Object_27')|O('Object_4'))&(p.hi[p.cp][:,2]>1.35)
    tetto=k&O('Object_27')&(c[:,1]<=Y)&(c[:,2]>1.05); via=k&(c[:,1]>Y)&(c[:,2]>1.035)
    # arco del parabrezza: lati liberi sul taglio, ordinati da un fianco all'altro
    V=p.v[np.unique(p.f[tetto])]; V=V[np.abs(V[:,1]-Y)<.004]; V=V[V[:,2]>1.2]; V=V[np.argsort(V[:,0])]; x=np.linspace(-1,1,25)*np.abs(V[:,0]).max(); z=np.array([V[np.argmin(np.abs(V[:,0]-a)),2] for a in x]); z=(z+z[::-1])/2; z=np.convolve(np.pad(z,2,'edge'),np.ones(5)/5,'valid')
    # montanti e traversa: pelle interna nera
    d=p.prendi(tetto); d.f=d.f[:,::-1]; d.uv=d.uv[:,::-1]; d.nn=-d.nn[:,::-1]; V2=d.v.copy(); us=np.unique(d.f); nv=np.zeros_like(V2); np.add.at(nv,d.f.ravel(),d.nn.reshape(-1,3)); nv/=np.linalg.norm(nv,axis=1,keepdims=True)+1e-9; V2[us]+=nv[us]*.022; d.v=V2; d.d=np.full(len(d.f),'plastica',object)
    p=unisci([p.prendi(~via),d,tubo(p,[(a,Y+.004,b-.014) for a,b in zip(x,z)],[(math.cos(t)*.020,math.sin(t)*.017) for t in np.arange(8)*math.pi/4],'plastica',ang=60)])
    return p
def magg_dopo(p):
    # capote ripiegata dietro i sedili, bordo dell'abitacolo, tappeti, leva, targhe
    # la coda e' alta 1.03 a y 1.6 e si stringe: la via segue il bordo
    pt=[(.735,.62),(.735,.86),(.715,1.10),(.655,1.31),(.53,1.455),(.34,1.53),(.14,1.555)]; pt=pt+[(-x,y) for x,y in pt[::-1]]; pt=np.array(pt); via=[(x*.90,y*.985,1.078+.012*math.cos(i)*0) for i,(x,y) in enumerate(pt)]
    L=[p,capote(p,via,.21,.165)]
    # cinghia e bottoni della capote, fregio lungo la cintura
    for x in (-.33,.33): L.append(tubo(p,[(x,1.40,1.05),(x,1.42,1.158),(x,1.52,1.170),(x,1.615,1.12),(x,1.62,1.03)],[(-.016,-.003),(.016,-.003),(.016,.003),(-.016,.003)],'plastica',ang=70,su=(1,0,0)))
    for x in (-.37,.37): L.append(scatola(p,(x,-.30,.302),(.21,.26,.008),'tappeto',smusso=.006)); L.append(scatola(p,(x,.68,.345),(.20,.14,.008),'tappeto',smusso=.006))
    # profilo morbido sulla cintura, dal montante alla capote
    for e in (1,-1): L.append(tubo(p,[(e*.755,y,1.036) for y in(.415,.55,.70,.85,1.0)],cerchio(.017,8,.8),'plastica',ang=70)); L.append(tubo(p,[(e*.755,y,1.036) for y in(-.76,-.45,-.1,.2,.405)],cerchio(.017,8,.8),'plastica','porta_as' if e>0 else 'porta_ad',ang=70))
    L+=[targa(p,-2.079,.575,True),targa(p,2.052,.61,False)]; return unisci(L)
TAB={
'maggiolina':dict(uid='4bd4',L=4.13,nome='Maggiolina Cabrio',rarita='speciale',tinte=['#a80c12'],massa=1330,capote=True,dsed=.52,scarico=(-.5,.27),cintura=1.03,alto_m=1.49,
  R=[('togli','corpo',dict(ob=r'^Object_(3|16|10x|18|17|19)$',c=lambda c:~((np.abs(c[:,0])<.13)&(c[:,1]<-.5)&(c[:,2]>1.36)))),
     ('togli','corpo',dict(ob=r'^Object_5$',box=(-.8,.8,.4,1.7,1,1.5))),('togli','corpo',dict(ob='^Object_5$',box=(.6,.8,-.7,.3,1,1.5))),('vetro','corpo',dict(ob='^Object_5$')),
     ('togli','corpo',dict(ob='^Object_2$',box=(-.6,.6,-.5,.8,1.4,1.6))),('togli','corpo',dict(ob='^Object_4$',box=(-.6,.6,.7,1.7,1,1.5))),('togli','corpo',dict(ob='^Object_27$',box=(-.65,.65,-.6,.9,1.4,1.6))),('togli','corpo',dict(ob='^Object_23$',box=(-.1,.1,.5,1,1.5,1.8))),('togli','corpo',dict(ob='^Object_23$',box=(-.3,.3,-2.1,-2,.5,.7))),
     ('cerchio','ruota',dict(ob='^Object_26$')),('gomma','ruota',dict(ob='^Object_25$')),('cromo','ruota',dict(ob='^Object_15$',box=(.85,.95,-1.4,1.4,.3,.42))),('cerchio','corpo',dict(ob='^Object_15$')),
     ('vernice','porta',dict(ob='^Object_27$',box=(.70,.95,-.80,.43,.36,1.0),min=300)),('vernice','porta',dict(ob='^Object_27$',box=(.70,.95,.1,.4,.8,1.0))),('vernice','porta',dict(ob='^Object_27$',box=(.75,.96,-.9,-.6,1.0,1.2),min=300)),
     ('specchio','porta',dict(ob='^Object_24$',box=(.75,.96,-.8,-.5,1,1.2))),('specchio','corpo',dict(ob='^Object_24$')),('plastica','porta',dict(ob='^Object_23$',box=(.7,.9,-.8,-.6,1,1.1))),('cromo','porta',dict(ob='^Object_14$')),
     ('pelle','corpo',dict(ob='^Object_22$')),('plastica','volante',dict(ob='^Object_23$',box=(.2,.6,-.85,-.55,.7,1.1),due=0)),('fondo','corpo',dict(ob='^Object_2$')),('interni','corpo',dict(ob='^Object_21$')),
     ('luci_ant','corpo',dict(ob='^Object_9$',min=60)),('freccia','corpo',dict(ob='^Object_9$')),('luci_ant','corpo',dict(ob='^Object_8$',max=20)),('luci_ant','corpo',dict(ob='^Object_(7|8)$')),('freccia','corpo',dict(ob='^Object_(10|12)$')),('luci_post','corpo',dict(ob='^Object_13$')),('luci_post','corpo',dict(ob='^Object_11$')),('freccia','corpo',dict(ob='^Object_6$')),('plastica','corpo',dict(ob='^Object_(4|20|23)$')),('vernice','corpo',dict(ob='^Object_27$'))],
  prima=magg_prima,dopo=magg_dopo,bordo=.06,bordofin=lambda a:a[2]<.99,
  porta=[(-.785,.36),(.408,.36),(.408,1.06),(-.60,1.06),(-.785,.98)],xest=9,xint=.60,riduci=[(con(ob='^Object_22$'),.24),(con(ob='^Object_26$'),.2),(con(ob='^Object_25$'),.45),(con(ob='^Object_15$'),.5),(con(ob='^Object_23$'),.22),(con(ob='^Object_27$'),.55)],
  volante=((.395,-.665,.925),-27),rvol=.185,campioni={'pelle':(2,(.50,.36,.23),0,.55,.08),'interni':(1,(.050,.047,.045),0,.8,.15)}),
}

# ---- attrezzi per i modelli con la vernice nella texture
def campiona(p,b):
    """colore medio (0..1, come nel file) di ogni triangolo nella texture b"""
    H,W=b.shape[:2]; r=0
    for w in ((1/3,1/3,1/3),(.7,.15,.15),(.15,.7,.15),(.15,.15,.7)): u=(p.uv*np.array(w)[None,:,None]).sum(1)%1; r=r+b[np.minimum(((1-u[:,1])*H).astype(int),H-1),np.minimum((u[:,0]*W).astype(int),W-1),:3]
    return r/4
def tappa(b,*R):
    """copre una scritta o uno stemma con il colore che le sta intorno"""
    for x0,y0,x1,y1 in R: z=np.concatenate([b[y0-2:y0,x0:x1].reshape(-1,b.shape[2]),b[y1:y1+2,x0:x1].reshape(-1,b.shape[2])]); b[y0:y1,x0:x1]=np.median(z,0)
    return b
VERDE=lambda c:liscio(c[...,1]/(np.maximum(c[...,0],c[...,2])+.02),1.12,1.35)*(c[...,1]>.08)
GIALLO=lambda c:liscio((c[...,0]-c[...,2])/(c[...,0]+.02),.45,.65)*(c[...,0]>.25)
CHIARO=lambda c:liscio(c.min(-1),.45,.6)*(np.ptp(c,axis=-1)<.12)
def vernicetex(m,cosa,lato=1024,nrm=True,forza=.7,copri=None,sporco=0):
    def f(IM):
        b=IM[m]['base'].copy(); b=copri(b) if copri else b; a=neutra(b,cosa)
        if sporco: u=b[...,:3]; g=((np.ptp(u,axis=-1)<.17)&(u.max(-1)<.62))|(cosa(u)>.3); a[...,:3]=np.where(g[...,None],np.maximum(a[...,:3].max(-1,keepdims=True),sporco),a[...,:3])
        r={'c':scrivi('vernice_c',ridim(a,lato,lato),True),'f':forza}
        if nrm and 'nrm' in IM[m]: r['n']=scrivi('vernice_n',ridim(IM[m]['nrm'],512,512),False)
        return r
    return f
def vetrata(p,corners,n=5,bombata=.03,nodo='corpo',dest='vetro',aggancia=.16):
    """vetro curvo fra quattro angoli (basso-sx, basso-dx, alto-dx, alto-sx visti da fuori), agganciati alla lamiera piu vicina"""
    V=p.v[np.unique(p.f[p.d=='vernice'])]; C=[]
    for c in corners: c=np.array(c,float); d=np.linalg.norm(V-c,axis=1); C.append(V[d.argmin()] if d.min()<aggancia else c)
    a,b,c,d=C; N=np.cross(b-a,d-a); N/=np.linalg.norm(N); G=[]
    for i in range(n+1):
        for j in range(n+1): u,v=i/n,j/n; q=(a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v; G.append(q+N*(bombata*4*u*(1-u)*(.6+.4*4*v*(1-v))-.006))
    return nuovo(p,G,quadri([(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(n) for j in range(n)]),dest,nodo,80)
def innesta(p,uid,giro,L,scegli,sposta,scala=(1,1,1)):
    q=carica(uid,giro,L); q=q.prendi(np.array([bool(re.search(scegli,x)) for x in q.nob])[q.ob]); q.v=q.v*np.array(scala)+np.array(sposta); q.ob=q.ob+len(p.nob); q.ma=q.ma+len(p.nma); q.cp=q.cp+len(p.lo); q.d=np.full(len(q.f),'plastica',object); q.nd=np.full(len(q.f),'corpo',object)
    nob,nma=p.nob+q.nob,p.nma+q.nma; r=unisci([p,q]); r.nob,r.nma=nob,nma; C=q.cp.max()+1; lo=np.full((C+1,3),0.); hi=lo.copy(); lo[:len(p.lo)]=p.lo; hi[:len(p.hi)]=p.hi; r.lo,r.hi=lo,hi; return r
def nomeob(p,rx): return np.array([bool(re.search(rx,x)) for x in p.nob]+[False])[p.ob]

# ---- le rare
def sport_prima(p):
    k=nomeob(p,'Game_Porsche911_0'); c=campiona(p,IMG['Porsche911']['base']); G=(VERDE(c)>.45)|(c[:,1]>c[:,0]*1.04)&(c[:,1]>c[:,2]*1.04)&(c.max(1)>.1); y=p.v[p.f].mean(1)
    dentro=np.isin(p.cp,[i for i in range(len(p.lo)) if p.lo[i][0]>-.74 and p.hi[i][0]<.74 and p.lo[i][1]>-.9 and p.hi[i][1]<1.4 and p.lo[i][2]>.3 and p.hi[i][2]<1.31])
    p=cambia(p,k,'img:Porsche911'); p=cambia(p,k&dentro,'int:Porsche911'); p=cambia(p,k&G&~dentro,'vernice'); p=cambia(p,k&(c[:,0]>.35)&(c[:,1]<.25*c[:,0]+.03)&(y[:,1]>1.8),'luci_post:Porsche911'); return p
def toro_prima(p):
    k=nomeob(p,'^Body'); c=campiona(p,IMG['Lamborginhi_base_phong']['base']); G=GIALLO(c)>.45; y=p.v[p.f].mean(1); T=':Lamborginhi_base_phong'
    dentro=np.isin(p.cp,[i for i in range(len(p.lo)) if p.lo[i][0]>-.80 and p.hi[i][0]<.80 and p.lo[i][1]>-1.15 and p.hi[i][1]<.75 and p.lo[i][2]>.12])
    p=cambia(p,k,'img'+T); p=cambia(p,k&dentro,'int'+T); p=cambia(p,k&G,'vernice'); p=cambia(p,k&(c.min(1)>.62)&(y[:,1]<-1.2),'luci_ant'+T); p=cambia(p,k&(c[:,0]>.25)&(c[:,1]<.4*c[:,0])&(y[:,1]>1.6),'luci_post'+T); return p
aggiungi=lambda *T:(lambda p:unisci([p]+[targa(p,*t) for t in T]))
ORIG=('interni','pelle')
TAB['sportiva']=dict(uid='e5d5',L=4.24,nome='Stoccarda Turbo',rarita='rarissima',tinte=['#c9ccd0','#9b0f14','#173a26','#d8d2c2','#1d2f4f'],massa=1080,cintura=.86,scarico=(.5,.33),
  R=[('luci_ant','corpo',dict(ob='Windows',box=(-.75,.75,-2,-1.8,.5,.85),due=0)),('luci_ant','corpo',dict(ob='Windows',box=(.45,.75,-2,-1.8,.5,.85))),('vetro','corpo',dict(ob='Windows')),('img:Porsche911','ruota',dict(ob='Wheel')),
     ('int:Porsche911','volante',dict(ob='Game_Porsche911_0',box=(.10,.53,-.68,-.30,.55,.96),due=0,min=500,max=520)),('togli','corpo',dict(ob='Game',box=(-.25,.25,-2.13,-2.07,.28,.43))),('img:Porsche911','corpo',{})],
  tex={'Porsche911':(0,0,1024,896)},ritocca={'Porsche911':lambda b:tappa(b,(882,918,1012,953),(872,976,1014,1016))},vtex=vernicetex('Porsche911',VERDE,sporco=.80,copri=lambda b:tappa(b,(650,906,744,938),(676,880,712,902),(922,478,950,505))),
  prima=sport_prima,dopo=aggiungi((-2.105,.37,True),(2.085,.505,False,0,.50,-12)),riduci=[(lambda p:nomeob(p,'Wheel'),.6),(lambda p:np.array([str(d).startswith('i') for d in p.d])&nomeob(p,'Game'),.62)],
  porta=[(-.645,.861),(-.707,.781),(-.728,.658),(-.728,.552),(-.719,.313),(.318,.318),(.389,.375),(.459,.507),(.521,.702),(.548,.861),(.64,1.152),(.52,1.205),(.3,1.222),(-.07,1.232),(-.19,1.150),(-.43,.89)],xest=.50,xint=.60,vern=(.0,.2))
TAB['toro']=dict(uid='888e',L=4.84,nome='Toro Furioso',rarita='rarissima',tinte=['#f2a900','#3e8f1f','#e2570f','#e8e8e6','#1a1b1d'],massa=1575,cintura=.8,cabina=(-.9,1.0),scarico=(0,.33),alto_m=1.14,
  R=[('togli','corpo',dict(ob='^Glass',box=(-1,1,-2.5,-1.3,.3,.9))),('vetro','corpo',dict(ob='^Glass')),('img:Lamborginhi_base_phong','ruota',dict(ob='^Wheel')),('int:Lamborginhi_base_phong','volante',dict(ob='^Body',box=(.25,.65,-.70,-.5,.5,.95),due=0,min=150)),('img:Lamborginhi_base_phong','corpo',{})],
  tex={'Lamborginhi_base_phong':(0,0,1024,896)},mr=0,mrtex={'Lamborginhi_base_phong':(.1,.42)},vtex=vernicetex('Lamborginhi_base_phong',GIALLO,nrm=False,copri=lambda b:tappa(b,(232,956,262,986))),prima=toro_prima,dopo=aggiungi((-2.40,.235,True),(2.23,.50,False)),
  porta=[(-.877,.6375),(-.807,.27),(.272,.305),(.4336,.819),(.383,.875),(.282,.869),(.298,1.05),(-.08,1.075),(-.403,1.055),(-.706,.945),(-1.06,.80),(-.877,.748)],xest=.55,xint=.62,vern=(.0,.18),dsed=.52)

# ---- il traffico di paese
def util_prima(p): return p
B='T188S_ucb_bottom'
TAB['utilitaria']=dict(uid='f57b',giro=90,L=3.84,nome='Virgola',tinte=COMUNI,massa=930,cintura=.85,scarico=(.42,.2),
  R=[('togli','corpo',dict(ob='^(brakes|headlight_glass|suspension)')),('gomma','ruota',dict(ob='^tire',c=lambda c:c[:,0]>99)),('img:T188S_tier_1t','ruota',dict(ob='^tire')),('cerchio','ruota',dict(ob='^rim')),('int:T188S_ucb_interior','volante',dict(ob='^interior',box=(.15,.6,-.62,-.38,.55,1.0),due=0,min=60,max=90)),
     ('vetro','porta',dict(ob='^door_glass')),('vernice','porta',dict(ob='^(door|sidemirror)',ma='body')),('int:T188S_ucb_interior','porta',dict(ob='^door_interior')),('img:'+B,'porta',dict(ob='^door_trim')),('specchio','porta',dict(ob='^sidemirror_glass')),
     ('luci_ant:T188S_headlights','corpo',dict(ob='^headlight')),('luci_post:T188S_backlights','corpo',dict(ob='^backlights')),('cromo','corpo',dict(ob='^exhaust')),('int:T188S_ucb_interior','corpo',dict(ma='interior')),('img:T188S_ucb_grill','corpo',dict(ma='grill')),('img:'+B,'corpo',dict(ma='bottom')),('vetro','corpo',dict(ma='glass$')),('vetroscuro','corpo',dict(ma='glassrim')),('vernice','corpo',dict(ma='body'))],
  tex={B:(0,0,512,512),'T188S_ucb_interior':(512,0,512,512),'T188S_tier_1t':(0,512,384,384),'T188S_backlights':(384,512,256,256),'T188S_headlights':(640,512,256,256),'T188S_ucb_grill':(384,768,256,128)},mrtex={B:(0,.62),'T188S_ucb_interior':(0,.8),'T188S_tier_1t':(0,.88),'T188S_backlights':(0,.2),'T188S_headlights':(.1,.2),'T188S_ucb_grill':(.2,.5)},
  ritocca={'T188S_headlights':lambda b:np.clip(b*2.1+.03,0,1),'T188S_backlights':lambda b:np.clip(b*np.array([1.75,1.3,1.3,1]),0,1)},riduci=[(lambda p:nomeob(p,'^rim'),.42),(lambda p:nomeob(p,'^exhaust'),.4)],dopo=aggiungi((-1.925,.36,True),(1.922,.40,False)),bordo=0)
def clas_media(p):
    k=nomeob(p,'MODERNHATCH_body')&~nomeob(p,'^wheel'); c=campiona(p,IMG['MODERNHATCH_body']['base']); y=p.v[p.f].mean(1)[:,1]; W=(c.min(1)>.42); lam=nomeob(p,'^headlights'); p=cambia(p,k&W&~lam,'vernice'); p=cambia(p,k&(c[:,0]>.12)&(c[:,1]<.55*c[:,0])&(y>1.4),'luci_post:MODERNHATCH_body'); p=cambia(p,lam,'luci_ant:MODERNHATCH_body'); return p
MB,MI='img:MODERNHATCH_body','int:MODERNHATCH_INTERIOR'
TAB['media']=dict(uid='055f',giro=90,L=4.10,nome='Sestante',tinte=['#e9e8e4','#a9adb0','#33383d','#6d1417','#27476b','#8b9099'],massa=1250,cintura=1.02,scarico=(.5,.25),
  R=[('togli','corpo',dict(ob='^headlights_GLASS')),(MB,'ruota',dict(ob='^wheel')),(MI,'volante',dict(ob='INTERIOR',box=(.15,.6,-.52,-.28,.78,1.2),due=0,min=300)),('vetro','porta',dict(ob='^door_f._GLASS')),(MI,'porta',dict(ob='^door_f._.*INTERIOR')),(MB,'porta',dict(ob='^door_f')),('vetro','corpo',dict(ob='GLASS')),(MI,'corpo',dict(ob='INTERIOR')),(MB,'corpo',{})],
  tex={'MODERNHATCH_body':(0,0,512,896),'MODERNHATCH_INTERIOR':(512,0,512,512)},ritocca={'MODERNHATCH_body':lambda b:b},vtex=vernicetex('MODERNHATCH_body',CHIARO,512,forza=.6),prima=clas_media,dopo=aggiungi((-2.065,.42,True),(1.985,.80,False)),bordo=0)
CB,CI='img:UCB_BOTTOM','int:GEN4DR_INTERIOR'
TAB['cittadina']=dict(uid='122a',giro=90,L=3.76,nome='Grillo',tinte=COMUNI,massa=900,cintura=.87,scarico=(.4,.24),ruota='ps',
  R=[('togli','corpo',dict(ob='^(Engine|Suspension|Numberplate|Hood_badge|Trunkdoor_badges|Hood_inner)')),('img:RB3_StampedEuro_chrome','ruota',dict(ob='^Wheel_R')),('gomma','ruota',dict(ob='^Wheel_F')),(CI,'volante',dict(ob='^Steering')),
     ('vetro','porta',dict(ob='^Door_Glass')),('vernice','porta',dict(ob='^Door_F._body')),(CB,'porta',dict(ob='^Door_inner')),(CI,'porta',dict(ob='^Doorcard')),('luci_ant:krmlgtbdy85_headlights','corpo',dict(ob='^Headlights_glass')),('luci_post:krmlgtbdy85_headlights','corpo',dict(ob='^Taillights_glass')),('vetro','corpo',dict(ma='GLASS')),(CI,'corpo',dict(ma='INTERIOR')),('vernice','corpo',dict(ma='^body')),(CB,'corpo',{})],
  tex={'UCB_BOTTOM':(0,0,512,512),'GEN4DR_INTERIOR':(512,0,512,512),'RB3_StampedEuro_chrome':(0,512,384,384),'krmlgtbdy85_headlights':(384,512,256,256)},ritocca={'krmlgtbdy85_headlights':lambda b:np.clip(b*1.35,0,1)},riduci=[(lambda p:nomeob(p,'^(Seats|Exhaust|Bottom)'),.6)],dopo=aggiungi((-1.888,.41,True),(1.79,.745,False)),bordo=0)
def sedili(p):
    k=nomeob(p,'^interior'); s=np.isin(p.cp,[i for i in range(len(p.lo)) if max(abs(p.lo[i][0]),abs(p.hi[i][0]))<.71 and p.lo[i][1]>-.62 and p.hi[i][1]<1.45 and p.hi[i][2]<1.40 and p.hi[i][2]-p.lo[i][2]>.05]); return cambia(p,k&s&(p.nd=='corpo'),'pelle')
STOFFA={'pelle':(2,(.085,.085,.09),0,.9,.35),'interni':(1,(.036,.036,.038),0,.8,.2)}
SB='img:dust_bottom'
TAB['suv']=dict(uid='2866',giro=90,L=4.34,nome='Murgia',tinte=['#e6e5e1','#6b5a41','#3a3f3c','#8f9498','#17191c','#5a1a16'],massa=1290,cintura=1.05,scarico=(-.45,.3),campioni=STOFFA,
  R=[('cerchio','ruota',dict(ob='^wheels_dust')),('img:WX220_tier_1t','ruota',dict(ob='^wheels_WX')),('plastica','volante',dict(ob='^interior',box=(.2,.62,-.95,-.5,.8,1.2),due=0,max=100)),('vetro','corpo',dict(ob='^glass_dust',box=(-.8,.8,-1.4,2.1,.95,1.6))),('togli','corpo',dict(ob='^glass_dust')),('vetroscuro','corpo',dict(ob='^glass_rim_dust_glass')),('interni','corpo',dict(ma='void')),('vernice','corpo',dict(ma='body')),('luci_ant:dust_headlights','corpo',dict(ma='headlights',box=(-1,1,-2.3,0,0,2))),('luci_post:dust_headlights','corpo',dict(ma='headlights')),(SB,'corpo',{})],
  tex={'dust_bottom':(0,0,512,512),'dust_headlights':(512,0,512,512),'WX220_tier_1t':(0,512,384,384)},mrtex={'dust_bottom':(0,.6),'dust_headlights':(.1,.2),'WX220_tier_1t':(0,.88)},ritocca={'dust_headlights':lambda b:np.clip(b*1.4,0,1)},prima=sedili,
  porta=[(-.882,1.109),(-.937,.72),(-.889,.384),(-.834,.355),(.109,.359),(.128,.887),(.205,1.45),(-.16,1.455),(-.41,1.375)],xest=.5,xint=.70,riduci=[(lambda p:nomeob(p,'^bottom'),.75),(lambda p:p.nd=='ruota',.75)],dopo=aggiungi((-2.20,.56,True),(2.165,.87,False)))
BB='img:solar_bottom'
def livrea(p):
    k=p.d=='vernice'; q=p.v[p.f[k]]; s=np.sign(q[...,0].mean(1))[:,None]; p.uv=p.uv.copy(); p.uv[k]=np.stack([.5+s*q[...,1]/4.9,q[...,2]/2.45],-1); return p
def gazzella(p):
    p=livrea(p); L=[p]; z=1.525
    L.append(scatola(p,(0,-.02,z+.012),(.50,.13,.018),'plastica','lampeggianti',.012))
    for e in(1,-1): L.append(scatola(p,(e*.335,-.02,z+.075),(.155,.115,.052),'lampeggiante','lampeggianti',.03)); L.append(tubo(p,[(e*.42,-.02,z-.04),(e*.42,-.02,z+.02)],cerchio(.02,8),'plastica','lampeggianti',su=(1,0,0)))
    L.append(scatola(p,(0,-.02,z+.055),(.165,.10,.032),'bianco','lampeggianti',.02)); L+=[targa(p,-2.325,.47,True),targa(p,2.315,.62,False)]; return unisci(L)
TAB['carabinieri']=dict(uid='7fd6',giro=90,L=4.62,nome='Gazzella',rarita='servizio',tinte=[],massa=1450,cintura=.98,scarico=(-.5,.25),campioni={**STOFFA,'extra':(15,(.02,.10,.75),0,.15,0)},
  R=[('cerchio','ruota',dict(ob='^wheels_solar_bottom')),('img:solar_tier','ruota',dict(ob='^wheels_solar_tier')),('plastica','volante',dict(ob='^interior',box=(.25,.65,-.9,-.45,.8,1.2),due=0,max=100)),('vetro','corpo',dict(ob='^glass_solar')),('togli','corpo',dict(ma='solar_glass$')),('vetroscuro','corpo',dict(ma='glass_rim')),('interni','corpo',dict(ma='void')),('vernice','corpo',dict(ma='body')),('luci_ant:solar_headlights','corpo',dict(ma='headlights',box=(-1,1,-2.4,0,.4,2))),('luci_ant','corpo',dict(ob='07 - Default')),('luci_post:solar_headlights','corpo',dict(ob='^stoplights_solar_headlights')),(BB,'corpo',{})],
  tex={'solar_bottom':(0,0,512,512),'solar_headlights':(512,0,512,512),'solar_tier':(0,512,384,384)},mrtex={'solar_bottom':(0,.6),'solar_headlights':(.1,.2),'solar_tier':(0,.88)},ritocca={'solar_headlights':lambda b:np.clip(b*1.4,0,1)},prima=sedili,vtex=lambda IM:{'c':(lambda im:(setattr(im,'name','livrea'),im.pack(),im)[2])(bpy.data.images.load('/opt/lavoro/mezzi/tex/livrea.png'))},
  porta=[(-.976,.959),(-1.0,.578),(-.976,.266),(.121,.30),(.138,.99),(.24,1.425),(0,1.435),(-.346,1.325),(-.80,1.12)],xest=.5,xint=.68,riduci=[(lambda p:p.nd=='ruota',.75)],dopo=gazzella)
TAB['berlina']={**TAB['carabinieri'],'nome':'Marchesa','rarita':'comune','tinte':['#c9ccce','#8f9498','#2b3036','#17191c','#e9e8e4','#5b1216'],'vtex':None,'dopo':aggiungi((-2.325,.47,True),(2.315,.62,False))}
def furg_dopo(p):
    p=unisci([p,targa(p,-2.505,.50,True),targa(p,2.485,.93,False,.50,.46)]); return p
TAB['furgone']=dict(uid='8a65',L=5.1,nome='Fatica 35',tipo='furgone',tinte=['#eeeeec','#eeeeec','#d9dbdc','#b9bcc0','#2f4a78'],massa=2000,cintura=1.25,cabina=(-1.35,2.4),scarico=(-.5,.3),dsed=.55,campioni={'pelle':(2,(.05,.055,.065),0,.9,.3)},
  R=[('togli','corpo',dict(ma='chrome|metal|black',box=(-.10,.10,-2.6,-2.2,.70,.95))),('togli','corpo',dict(ma='chrome|metal|black',box=(-.7,.7,2.2,2.6,1.0,1.45),max=700)),('togli','ruota',dict(ob='wheel_brakes|wheel_metal_dark|_wheel_chrome')),('gomma','ruota',dict(ob='wheel_wheel_rubber')),('cerchio','ruota',dict(ob='.._wheel_metal')),('plastica','ruota',dict(ob='.._wheel_black')),('plastica','volante',dict(ob='driving_wheel_sits')),('plastica','corpo',dict(ob='driving_wheel')),
     ('togli','corpo',dict(ob='frontlights_(chrome|black)|frontlamps|backlights_(chrome|black)|blinker')),('luci_ant','corpo',dict(ob='frontlights_glass')),('luci_post','corpo',dict(ob='brakelights|backlights_glass')),('bianco','corpo',dict(ob='rearlamps')),('specchio','porta',dict(ob='exterior_mirror')),('togli','corpo',dict(ob='exterior_glass',box=(-1.3,1.3,-3,-1.5,.2,.8))),('togli','corpo',dict(ob='exterior_glass',box=(-1.3,1.3,2.2,3,.2,3))),('vetro','corpo',dict(ob='exterior_glass')),
     ('pelle','corpo',dict(ob='interior_sits')),('interni','corpo',dict(ob='interior_')),('cromo','corpo',dict(ma='chrome')),('scuro','corpo',dict(ma='metal')),('vernice','corpo',dict(ma='varnish')),('plastica','corpo',{})],
  porta=[(-1.557,1.26),(-1.484,.928),(-1.152,.822),(-1.045,.545),(-1.016,.409),(-.5,.409),(-.356,1.141),(-.356,2.036),(-.85,2.036),(-1.2,1.70)],xest=.6,xint=.86,dopo=furg_dopo,bordo=.09,ang=28,
  riduci=[(lambda p:nomeob(p,'exterior_black'),.26),(lambda p:nomeob(p,'wheel_metal'),.28),(lambda p:nomeob(p,'wheel_(black|wheel)'),.5),(lambda p:nomeob(p,'exterior_varnish'),.62),(lambda p:nomeob(p,'driving|interior_|chrome|brakelights'),.45)])
NOPAN='^Text|^Cube|^Plane.09[02]|^Plane.041|^Plane.043'
def panda_prima(p):
    p=innesta(p,'122a',90,3.8,r'^(Seats|Dashboard|interior_)',(0,.02,.03),(.93,.95,1)); n=nomeob(p,'^(Seats|Dashboard|interior_GEN)'); p=cambia(p,n,CI); y=p.v[p.f].mean(1); p=p.prendi(~(n&nomeob(p,'^interior_')&(y[:,2]>1.02)))
    L=[p]
    for e,s in((1,'porta_as'),(-1,'porta_ad')):
        q=[(e*.68,-.40,.905),(e*.68,.392,.915),(e*.60,.398,1.275),(e*.60,-.17,1.262)]; r=[(e*.68,.49,.935),(e*.68,1.178,.935),(e*.60,1.06,1.275),(e*.60,.488,1.282)]
        L+=[vetrata(p,q if e>0 else [q[1],q[0],q[3],q[2]],4,.012,s),vetrata(p,r if e>0 else [r[1],r[0],r[3],r[2]],4,.012)]
        t=[(e*.68,-.54,.95),(e*.68,-.40,.905),(e*.60,-.17,1.262),(e*.605,-.19,1.268)]; L.append(vetrata(p,t if e>0 else [t[1],t[0],t[3],t[2]],3,.0,s))
    L.append(vetrata(p,[(-.62,-.62,.945),(.62,-.62,.945),(.55,-.21,1.33),(-.55,-.21,1.33)],7,.035)); L.append(vetrata(p,[(.58,1.60,.965),(-.58,1.60,.965),(-.53,1.25,1.335),(.53,1.25,1.335)],7,.02))
    return unisci(L)
TAB['compatta']=dict(altri=['122a'],uid='72669',giro=90,L=3.42,nome='Orsetta',tinte=['#e9e8e2','#7c1417','#c9b98a','#3f5d3a','#7fa0b4','#d9d9d6','#23364f'],massa=720,liscia=(4,38),cintura=.93,scarico=(-.4,.22),alto_m=1.40,ang=26,rvol=.18,volante=((.33,-.24,.86),-30),dsed=.46,larga=.94,
  R=[('togli','corpo',dict(ob=NOPAN)),('gomma','ruota',dict(ob=r'^Cylinder(|\.002|\.004|\.006)_')),('cerchio','ruota',dict(ob='^Cylinder')),('vernice','porta',dict(ma=r'\.169$')),('plastica','porta',dict(ma=r'\.(054|162)$')),('vernice','corpo',dict(ma=r'\.168$')),('luci_post','corpo',dict(ob=r'^Plane\.00[13]_')),('arancio','corpo',dict(ob=r'^Plane\.(002_0|004_1|096)')),('luci_ant:faroq','corpo',dict(ob=r'^Plane\.004_0')),('plastica','corpo',{})],
  tex={'GEN4DR_INTERIOR':(0,0,512,512)},prima=panda_prima,riduci=[(lambda p:nomeob(p,'^Cylinder(|.002|.004|.006)_'),.2),(lambda p:nomeob(p,'^Cylinder.00[1357]'),.8),(lambda p:nomeob(p,'^Seats'),.7)],dopo=aggiungi((-1.735,.40,True),(1.715,.42,False)),bordo=.06)
def cinq_prima(p):
    L=[p,vetrata(p,[(-.475,-.725,.90),(.475,-.725,.90),(.40,-.43,1.205),(-.40,-.43,1.205)],7,.035,aggancia=.0),vetrata(p,[(.325,1.035,.965),(-.325,1.035,.965),(-.30,.84,1.165),(.30,.84,1.165)],5,.02,aggancia=0)]
    for e,s in((1,'porta_as'),(-1,'porta_ad')):
        o=lambda q:q if e>0 else [q[1],q[0],q[3],q[2]]
        L+=[vetrata(p,o([(e*.545,-.50,.855),(e*.545,.215,.855),(e*.49,.19,1.165),(e*.49,-.27,1.165)]),4,.012,s,aggancia=0),vetrata(p,o([(e*.553,.31,.845),(e*.553,.79,.85),(e*.512,.56,1.12),(e*.507,.32,1.13)]),4,.012,aggancia=0)]
    return unisci(L)
TAB['cinquecento']=dict(uid='0d15',L=2.97,nome='Cinquina',rarita='rara',tinte=['#bfdcd8','#e8e0c8','#9c1a1c','#e9e8e4','#5f87a3','#d9b43a'],massa=500,cintura=.80,scarico=(-.23,.24),dsed=.42,campioni={'pelle':(2,(.30,.045,.03),0,.55,.1)},
  R=[('togli','corpo',dict(ob=r'Object_(12|13|14|15|16|23)$')),('togli','corpo',dict(ob='Object_29$',box=(-.3,.4,-.64,-.6,.8,.84))),('togli','corpo',dict(ob='Object_18$',box=(-.1,.1,-1.5,-1.3,.5,.62))),
     ('cromo','ruota',dict(ob='Object_11$',box=(.55,.70,-1.2,1.05,.1,.4))),('gomma','ruota',dict(ob='Object_(20|21)$')),('cerchio','ruota',dict(ob='Object_22$')),('plastica','volante',dict(ob='Object_3$',box=(.05,.4,-.56,-.36,.65,1.0),due=0)),
     ('vernice','porta',dict(ob='Object_18$',box=(.45,.68,-.7,.3,.27,1.22),min=400)),('interni','porta',dict(ob='Object_18$',box=(.5,.6,-.62,.2,.37,.8))),('cromo','porta',dict(ob='Object_11$',box=(.46,.66,-.45,.28,.5,.9))),('plastica','porta',dict(ob='Object_24$')),
     ('luci_ant','corpo',dict(ob='Object_(9|10)$',box=(-.6,.6,-1.5,-1.2,.3,.7))),('luci_ant','corpo',dict(ob='Object_31$',box=(-.6,.6,-1.5,-1.2,.3,.8))),('luci_post','corpo',dict(ob='Object_(17|18|31|9)$',box=(.33,.62,1.15,1.5,.28,.68))),
     ('vetro','corpo',dict(ob='Object_(8|23)$')),('pelle','corpo',dict(ob='Object_18$',box=(.05,.52,0,.3,.3,.82))),('capote','corpo',dict(ob='Object_(6|30)$')),('vernice','corpo',dict(ob='Object_(17|18)$')),('interni','corpo',dict(ob='Object_(11|2|22|26)$',box=(-.6,.6,-.66,1.3,.3,1.4))),('cromo','corpo',dict(ob='Object_(2|11|22|26)$')),('fondo','corpo',dict(ob='Object_(19|29)$')),('interni','corpo',dict(ob='Object_(27|28|30|4|5)$')),('plastica','corpo',{})],
  prima=cinq_prima,dopo=aggiungi((-1.47,.235,True,0,.40),(1.455,.47,False,0,.34,-14)),bordo=0,riduci=[(lambda p:nomeob(p,'Object_(24|25)$'),.32),(lambda p:nomeob(p,'Object_(11|6|30|28|3)$'),.42),(lambda p:nomeob(p,'Object_(21|22)$'),.6),(lambda p:nomeob(p,'Object_(17|18)$'),.75)])

# ---- due ruote, ape, bicicletta
def base2(nome,C):
    bpy.ops.wm.read_factory_settings(use_empty=True); IM=immagini(C['uid']); IMG.update(IM); p=carica(C['uid'],C.get('giro',0),C['L']); return p
def finisci(nome,p,C,A,O,extra,immv=None):
    """centra a meta passo, mette a terra, scrive la meta e consegna"""
    a,b,r,w=extra['a'],extra['p'],extra['r'],extra['w']; m0=(a[1]+b[1])/2; sp=np.array([0,-m0,0]); p.v=p.v+sp; O={k:(np.array(v[0])+sp,*v[1:]) for k,v in O.items()}
    H=p.v[np.unique(p.f)]; y0,y1=H[:,1].min(),H[:,1].max(); W=C.get('W',.42); g2=lambda v:g(np.array(v)+sp); gu=np.array(C['guid'])
    meta={'nome':C['nome'],'tipo':C['tipo'],'rarita':C.get('rarita','comune'),'tinte':C['tinte'],'lunghezza':round(y1-y0,3),'larghezza':round(np.ptp(H[:,0]),3),'altezza':round(H[:,2].max(),3),'passo':round(b[1]-a[1],3),'carreggiata':extra.get('car',0),'raggioRuota':round(r,3),'larghezzaRuota':w,'massa':C['massa'],
      'ruote':{k[6:]:g(v[0]) for k,v in O.items() if k.startswith('ruota_')},'guidatore':g2(gu),'passeggero':g2(C['pass']),'mani':[g2(x) for x in C['mani']],'piedi':[g2(x) for x in C['piedi']],'volante':g2(C['vol']),'inclinazioneSterzo':round(math.radians(extra.get('rake',0)),3),'uscita':{'s':[round(W+.45,2),0,round(-(gu+sp)[1],2)],'d':[round(-W-.45,2),0,round(-(gu+sp)[1],2)]},
      'fari':[g2(x) for x in C['fari']],'stop':[g2(x) for x in C['stop']],'scarico':g2(C['scar']),'scatole':C['scatole'],'capote':False,**C.get('piu',{})}
    esporta(nome,p,C,A,meta,O,immv)
def ruotaasse(p,k,c,asse,gradi):
    R=np.array(Matrix.Rotation(gradi,3,Vector(asse))); vi=np.unique(p.f[k]); m=np.unique(p.f[~k]); 
    comuni=np.intersect1d(vi,m)
    if len(comuni): b=len(p.v); mappa=np.arange(len(p.v)); mappa[vi]=b+np.arange(len(vi)); p.v=np.concatenate([p.v,p.v[vi]]); p.f=p.f.copy(); p.f[k]=mappa[p.f[k]]; vi=mappa[vi]
    p.v=p.v.copy(); p.v[vi]=(p.v[vi]-c)@R.T+c; p.nn=p.nn.copy(); p.nn[k]=p.nn[k]@R.T; return p
def piano(P):
    q=P-P.mean(0); n=np.linalg.svd(q,full_matrices=False)[2][2]; return n*np.sign(n[0])
def raddrizza(p,ta,tp,avanti):
    """toglie inclinazione e sterzata: tp, ta = triangoli delle gomme dietro e davanti; avanti = triangoli che sterzano"""
    n=piano(p.v[np.unique(p.f[tp])]); ax=np.cross(n,[1,0,0]); s=np.linalg.norm(ax); p=ruotaasse(p,np.ones(len(p.f),bool),np.zeros(3),ax/s,math.asin(s)); return p
def moto(nome):
    C=dict(uid='15e6',L=2.35,nome='Milwaukee Custom',tipo='moto',rarita='rara',tinte=['#7d0f16','#101114','#1c3557','#d8d5cc','#b8520f'],massa=290,W=.45,guid=(0,.36,.78),mani=[(.33,-.20,1.12),(-.33,-.20,1.12)],piedi=[(.22,-.25,.40),(-.22,-.25,.40)],vol=(0,-.30,1.10),fari=[(0,-.62,.93)],stop=[(0,1.17,.69)],scar=(-.17,1.05,.35),scatole=[{'c':[0,.55,0],'m':[.32,.45,1.12]}])
    C['pass']=(0,.80,.86); p=base2(nome,C); T='img:texture1gloss'; M=dict(Mirror='specchio',black_chrome='scuro',black_mate='plastica',black_plastic='plastica',body_color='vernice',brakedisc=T,brakelight='luci_post:texture1gloss',chrome='cromo',headlight='luci_ant',reflectors=T,seat=T,spdglass='togli',texture1gloss=T,texture2mate=T,texture3aluminium=T,tire=T,wingblackmate='plastica')
    p=regole(p,[(d,'corpo',dict(ma='^'+m+'$')) for m,d in M.items()]); G=np.array([x.startswith('tire') for x in p.nma])[p.ma]; c=p.v[p.f].mean(1); p=raddrizza(p,G&(c[:,1]<0),G&(c[:,1]>0),None)
    # sterzata: gruppo davanti alla linea della forcella
    def giu(p):
        n=p.cp.max()+1; q=p.v[p.f]; lo=np.full((n,3),1e9); hi=-lo
        for k in range(3): np.minimum.at(lo,p.cp,q[:,k]); np.maximum.at(hi,p.cp,q[:,k])
        return lo,hi
    lo,hi=giu(p); e=(lo+hi)/2; av=(e[:,1]<-.385+.44*(e[:,2]-1.0))|((e[:,2]>1.045)&(e[:,1]<.0)&(hi[:,2]>1.09)); G=np.array([x.startswith('tire') for x in p.nma])[p.ma]; S=av[p.cp]
    P=p.v[np.unique(p.f[G&S])]; n=piano(P); ca=(P.min(0)+P.max(0))/2; rk=math.atan(.44); asse=np.array([0,math.sin(rk),math.cos(rk)]); per=ca+asse*.75+np.array([0,.10,0]); per[0]=0
    # asse di sterzo: parallelo ai tubi, passa per il canotto
    can=np.array([0,-.33,1.0]); t=np.cross(asse,[1,0,0]); ang=math.atan2(np.dot(n,t),n[0]); p=ruotaasse(p,S,can,asse,-ang); P=p.v[np.unique(p.f[G&S])]; ca=(P.min(0)+P.max(0))/2
    sel=S.copy(); p=ruotaasse(p,sel,can,(0,0,1),0); vi=np.unique(p.f[S]); D=p.v[np.unique(p.f[G&~S])]; cp_=(D.min(0)+D.max(0))/2; p.v[:,0]-=cp_[0]; p.v[vi,0]-=ca[0]-cp_[0]; ca[0]=0; cp_[0]=0
    lo,hi=giu(p); e=(lo+hi)/2; ra,rp=np.ptp(P[:,2])/2,np.ptp(D[:,2])/2
    for cen,nd,ok in((ca,'ruota_a',av),(cp_,'ruota_p',~av)):
        k=(np.hypot(e[:,1]-cen[1],e[:,2]-cen[2])<.05)&((hi-lo)[:,2]<2*ra+.02)|((np.hypot(e[:,1]-cen[1],e[:,2]-cen[2])<rp*.8)&((hi-lo)[:,2]<.05)&((hi-lo)[:,1]<.05)&(np.abs(e[:,0])<.03)); p=cambia(p,k[p.cp]&ok[p.cp],nd=nd)
    p=cambia(p,S&(p.nd=='corpo'),nd='sterzo'); cv=(lo[:,2]<.07)&(np.abs(e[:,1])<.45); p=cambia(p,cv[p.cp]&(p.nd=='corpo'),nd='cavalletto'); print('nota cavalletto',cv.sum(),'ruote',ca,cp_,ra,rp,'sterzata',math.degrees(ang))
    zt=min(p.v[np.unique(p.f[G])][:,2].min(),9); z0=min(ca[2]-ra,cp_[2]-rp); p.v[:,2]-=z0; ca[2]-=z0; cp_[2]-=z0; can[2]-=z0
    tr=lambda n:np.array([x==n for x in p.nma])[p.ma]
    p=semplifica(p,tr('chrome'),.22,40); p=semplifica(p,np.array([x in('texture1gloss','texture2mate','reflectors') for x in p.nma])[p.ma],.34,40); p=semplifica(p,np.array([x in('wingblackmate','black_chrome') for x in p.nma])[p.ma],.6)
    A=Atlante(1024,1024); A.metti('texture1gloss',np.clip(IMG['texture1gloss']['base']*1.15,0,1),(.25,.42),(0,0,1024,896)); p=unisci([p,targa(p,1.195,.56,False,0,.24,-8)])
    R=np.array(Matrix.Rotation(-rk,3,'X')); finisci(nome,p,C,A,{'sterzo':(can,R),'ruota_a':(ca,),'ruota_p':(cp_,),'cavalletto':((.0,-.12,.27),)},dict(a=ca,p=cp_,r=rp,w=.16,rake=math.degrees(rk)))
def vespa(nome):
    C=dict(uid='eada',giro=180,L=1.77,nome='Calabrone 125',tipo='moto',tinte=['#b3161b','#e8e0c8','#9fc3bd','#e9e8e4','#d9a514','#2c4a3a'],massa=105,W=.38,guid=(0,.18,.80),mani=[(.30,-.24,.95),(-.30,-.24,.95)],piedi=[(.14,-.18,.27),(-.14,-.18,.27)],vol=(0,-.28,.98),fari=[(0,-.42,1.02)],stop=[(0,.86,.48)],scar=(-.12,.70,.18),scatole=[{'c':[0,.5,0],'m':[.24,.42,.86]}])
    C['pass']=(0,.50,.82); p=base2(nome,C); p=regole(p,[('gomma','ruota_p',dict(ob='Cylinder.005_0',min=3000,c=lambda c:np.hypot(c[:,1]-.558,c[:,2]-.215)>.128)),('cerchio','ruota_p',dict(ob='Cylinder.005_0')),('gomma','ruota_a',dict(ma='Rubber',ob='Cylinder')),('cerchio','ruota_a',dict(ob='Cylinder.002')),
      ('vernice','sterzo',dict(ma='Lego',box=(-.3,.3,-1,-.20,.2,1.2),c=lambda c:(c[:,1]<-.34)&(c[:,2]<.6))),('vernice','sterzo',dict(ma='Lego',box=(-.3,.3,-.45,-.2,.86,1.2))),('luci_ant','sterzo',dict(ma='PBR',box=(-.12,.12,-.46,-.36,.95,1.1))),('gomma','sterzo',dict(ma='Rubber',box=(-.4,.4,-.3,-.15,.9,1.0))),('cromo','sterzo',dict(ma='PBR',box=(-.4,.4,-.45,-.15,.92,1.1))),('cromo','sterzo',dict(ma='PBR',box=(-.15,.15,-.82,-.50,.4,.66))),('scuro','sterzo',dict(ma='Steel',box=(-.2,.2,-.85,-.55,.1,.6))),
      ('vernice','corpo',dict(ma='Lego')),('cromo','corpo',dict(ma='PBR')),('luci_post','corpo',dict(ma='Material.003')),('pelle','corpo',dict(ma='Leather',box=(-.15,.15,0,.7,.6,.9))),('plastica','corpo',dict(ma='Leather|Rubber')),('cerchio','corpo',dict(ma='Steel')),('plastica','corpo',{})])
    q=lambda nd:p.v[p.f[(p.nd==nd)&(p.d=='gomma')]].reshape(-1,3); a,b=q('ruota_a'),q('ruota_p'); ca,cb=(a.min(0)+a.max(0))/2,(b.min(0)+b.max(0))/2; r=np.ptp(b[:,2])/2; z0=b[:,2].min(); p.v[:,2]-=z0; ca[2]-=z0; cb[2]-=z0; rk=math.radians(24); can=np.array([0,-.30,.92-z0])
    dz=ca[2]-r; k=np.isin(p.nd,('ruota_a',)); p.v=p.v.copy(); p.v[np.unique(p.f[k]),2]-=dz; ca[2]-=dz
    L=[p]
    for e in(1,-1): L.append(tubo(p,[(e*.07,.10,.22),(e*.12,.13,.10),(e*.17,.15,.012),(e*.20,.15,.008)],cerchio(.011,7),'cromo','cavalletto',su=(1,0,0)))
    L.append(targa(p,.875,.33,False,0,.20,-18)); p=unisci(L)
    p=semplifica(p,p.d=='cerchio',.20,40); p=semplifica(p,p.d=='gomma',.40,45); p=semplifica(p,p.d=='cromo',.55,45); p=semplifica(p,p.d=='vernice',.85,45)
    A=Atlante(1024,256,{'pelle':(2,(.022,.021,.021),0,.45,.1)}); C['lonttri']=1100; finisci(nome,p,C,A,{'sterzo':(can,np.array(Matrix.Rotation(-rk,3,'X'))),'ruota_a':(ca,),'ruota_p':(cb,),'cavalletto':((0,.10,.22),)},dict(a=ca,p=cb,r=r,w=.09,rake=math.degrees(rk)))
def bicicletta(nome):
    C=dict(uid='08d2',giro=180,L=1.85,nome='Bicicletta',tipo='bici',tinte=[],massa=15,W=.3,guid=(0,.35,.98),mani=[(.25,-.25,1.02),(-.25,-.25,1.02)],piedi=[(.12,.1,.3),(-.12,.1,.3)],vol=(0,-.4,1.0),fari=[(0,-.5,.9)],stop=[(0,.9,.5)],scar=(0,0,0),scatole=[{'c':[0,.5,0],'m':[.22,.5,.9]}])
    C['pass']=(0,.7,.8); p=base2(nome,C); m=p.nma[0]; p=regole(p,[('img:'+m,'corpo',{})]); i=IMG[m]; A=Atlante(1024,1024); A.metti(m,i['base'],i['mr'],(0,0,1024,896)); q=p.v[np.unique(p.f)]; r=.34; lo,hi=q.min(0),q.max(0); L=[p]
    k=(q[:,2]<.02); ys=q[k][:,1]; a,b=ys[ys<0].mean(),ys[ys>0].mean(); L.append(tubo(p,[(.03,.12,.27),(.13,.17,.10),(.20,.20,.006)],cerchio(.009,6),'scuro',su=(1,0,0))); p=unisci(L); C['lonttri']=1200; C['lontmin']=.1
    finisci(nome,p,C,A,{'ruota_a':((0,a,r),),'ruota_p':((0,b,r),)},dict(a=(0,a,r),p=(0,b,r),r=r,w=.04))
DUE={'moto':moto,'vespa':vespa,'bicicletta':bicicletta}
