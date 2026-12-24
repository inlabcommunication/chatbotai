# Trame di scalinata, stadio, stazione nuova e tensostruttura: cemento a casseforme, blocchi, pietra dei gradini, calce, pannelli, telone, terra con aghi, masselli, griglie. Python con numpy, scipy, PIL.
import sys,os; Q=os.path.dirname(os.path.abspath(__file__)); src=open(Q+'/luoghi_trame.py').read().split('# tufo della masseria')[0]; exec(src)
R=np.random.default_rng(21); N=1024; Y,X=np.mgrid[0:N,0:N]
def nor(a): return (a-a.mean())/a.std()
def g(n,lato=N): return nor(grigio(foto(n,'Color',lato)))
def colate(n,sx,sy,soglia): return np.clip(nor(gf(R.normal(size=(n,n)),(sy,sx),mode='wrap'))-soglia,0,3)
con=g('Concrete034'); pla=g('Plaster003'); tra=g('Travertine009')
# cemento gettato in casseforme di tavole: 3 m, 24 tavole da 12,5 cm
nt=24; bo=np.linspace(0,N,nt+1)+np.r_[0,R.normal(0,3,nt-1),0]; c=np.zeros((N,N,3)); h=np.zeros((N,N)); on=rumore(N,22)*1.6
for i in range(nt):
    m=(Y+on>=bo[i])&(Y+on<bo[i+1]) if 0<i<nt-1 else ((Y+on>=bo[i])&(Y+on<bo[i+1]))|((Y+on<0) if i==0 else (Y+on>=N)); v=nor(gf(R.normal(size=(N,N)),(1.2,60),mode='wrap')); t=R.normal(0,.05); d=np.minimum(np.abs(Y+on-bo[i]),np.abs(Y+on-bo[i+1]))
    q=np.array([.62,.572,.495])*(1+t*.8)*np.array([1+R.normal(0,.007),1,1+R.normal(0,.016)]); col=q*(1+.035*v)[...,None]*(1-.22*np.exp(-d/2.0))[...,None]; c[m]=col[m]; h[m]=(R.normal(0,.5)+.18*v-1.1*np.exp(-d/2.5))[m]
c*=(1+.05*con+.03*pla+.05*rumore(N,60))[...,None]; c*=(1-.09*colate(N,9,120,1.0))[...,None]; ch=colate(N,30,40,.9)[...,None]*.16; c=c*(1-ch)+np.array([.80,.78,.73])*ch
bu=np.clip(rumore(N,2.2)-2.3,0,1.2); c*=(1-.35*bu)[...,None]; salva('cassero',c,h*.8+.16*con-.8*bu,1.5,None,512)
# blocchi di cemento 50x20, 2 m
n=512; Y2,X2=np.mgrid[0:n,0:n]; r=(Y2*10//n); xx=(X2+(r%2)*n//8)%n; dx=np.minimum(xx%(n//4),n//4-1-xx%(n//4)); dy=np.minimum(Y2*10%n,n-1-Y2*10%n)/10; d=np.minimum(dx,dy); id_=(r*7+xx//(n//4)*13)%40; T=R.normal(0,.055,40)[id_]; cc=g('Concrete034',n)
c=np.array([.66,.62,.53])*(1+T*.7+.05*cc+.05*rumore(n,24))[...,None]; w=np.exp(-d/1.6)[...,None]; c=c*(1-.55*w)+np.array([.48,.46,.42])*.55*w; salva('blocchi',c,np.clip(d/3,0,1)*.8+.2*cc,1.6)
# pietra chiara dei gradini: lastre da 1-1,4 m, licheni e scoli scuri in orizzontale; 4 m
ta=np.array([0,1.1,2.35,3.2,4])*N/4; dx=np.min([np.abs(X-t) for t in ta],0); id_=np.searchsorted(ta,X,side='right'); T=R.normal(0,.035,8)[id_%8]
c=np.array([.90,.87,.80])*(1+T+.035*tra+.035*con+.03*rumore(N,50))[...,None]; li=np.clip(nor(gf(R.normal(size=(N,N)),(1.6,16),mode='wrap')+.6*nor(gf(R.normal(size=(N,N)),(14,50),mode='wrap')))-1.0,0,1.6); c=c*(1-.10*li)[...,None]; mu=np.clip(rumore(N,14)-1.7,0,1)[...,None]*.18; c=c*(1-mu)+np.array([.46,.45,.36])*mu
salva('gradini',c,.22*tra+.15*con-.15*li,1.4,None,512)
# calce bianca dei muri, con scoli grigi; 4 m
c=np.array([.93,.915,.875])*(1+.018*pla+.02*rumore(N,60))[...,None]; c*=(1-.022*colate(N,7,110,1.0)-.02*np.clip(rumore(N,30)-1,0,2))[...,None]; salva('calce',c,pla*.25,1.4,512,512)
# intonaco beige grigio della stazione a specchiature di 1,2 m; 3,6 m
dx=np.min([np.abs(X-t) for t in (0,N/3,2*N/3,N)],0); T=np.array([.02,-.015,.0])[(X*3//N)]; c=np.array([.87,.825,.735])*(1+T+.03*pla+.03*con+.035*rumore(N,70))[...,None]; c*=(1-.035*colate(N,8,120,1.0))[...,None]*(1-.30*np.exp(-dx/1.8))[...,None]; salva('pannelli',c,.25*pla-1.0*np.exp(-dx/2.5),1.4,512,512)
# telone: teli da 2 m con cuciture, polvere e muffe che scendono; 4 m
dx=np.min([np.abs(X-t) for t in (0,N/2,N)],0); tr=np.sin(X*2*np.pi*128/N)*np.sin(Y*2*np.pi*128/N); c=np.array([.70,.65,.545])*(1+.012*tr+.03*rumore(N,60)+.02*con)[...,None]; c*=(1-.05*colate(N,10,150,.6)-.02*np.clip(rumore(N,12)-1.2,0,2))[...,None]; c*=(1+.10*np.exp(-(dx/9)**2)-.22*np.exp(-((dx-11)/2.5)**2))[...,None]; salva('telone',c,1.2*np.exp(-(dx/9)**2)+.1*rumore(N,40),1.0,512,512)
# terra secca con aghi di pino; 3 m
a=foto('Ground054','Color',512); q=nor(grigio(a)); gr=nor(grigio(foto('Grass004','Color',512))); m=np.clip(rumore(512,30)*.5+.45,0,1)[...,None]; c=(np.array([.60,.49,.36])*(1-m)+np.array([.66,.575,.40])*m)*(1+.16*q+.10*gr)[...,None]; salva('terrapini',c,.5*q+.4*gr,1.6)
a=foto('Grass004','Color',256); a=a/a.mean((0,1))*np.array([.25,.385,.155]); salva('erbafinta',np.clip(a,0,1)**.8*.9)
# masselli autobloccanti grigi; 2 m
a=foto('PavingStones128','Color',512); q=grigio(a); c=np.array([.66,.635,.59])*(q/q.mean())[...,None]**.4*(1+.05*rumore(512,30))[...,None]; salva('masselli',c); Image.open(glob.glob(f'{A}PavingStones128/*_NormalGL.jpg')[0]).resize((512,512),Image.LANCZOS).save(O+'masselli_n.png')
# mattoni vecchi del parapetto del ponte, bruni e consumati; 1,2 m
a=foto('Bricks076A','Color',512); q=nor(grigio(a)); c=np.clip(a/a.mean((0,1))*np.array([.60,.47,.375])*(1+.10*rumore(512,20)-.12*np.clip(rumore(512,9)-1,0,2))[...,None],0,1); salva('mattoni',c); Image.open(glob.glob(f'{A}Bricks076A/*_NormalGL.jpg')[0]).resize((512,512),Image.LANCZOS).save(O+'mattoni_n.png')
# stessa muratura del ponte, piu' dorata
a=np.asarray(Image.open(O+'viad_c.png').convert('RGB'),float)/255; salva('viadoro',a*np.array([1.04,1.0,.94])); Image.open(O+'viad_n.png').save(O+'viadoro_n.png')
# griglie e reti con i fori: orsogrill zincato (0,5 m: bacchette ogni 6,25 cm e una traversa), rete alta verde (1 m, maglia 12,5 cm)
def fori(nome,col,al): Image.fromarray((np.dstack([np.ones(al.shape+(3,))*np.array(col),al])*255).astype('uint8'),'RGBA').save(O+nome+'_c.png')
n=128; Y3,X3=np.mgrid[0:n,0:n]; fori('retegriglia',[.72,.73,.73],(((X3%16)<5)|(Y3<5)).astype(float)); fori('retealta',[.10,.26,.17],(((X3%16)<1)|((Y3%16)<1)).astype(float))
# cartello della stazione
im=Image.new('RGB',(512,96),(12,42,120)); D=ImageDraw.Draw(im); D.rectangle([5,5,506,90],outline=(245,245,245),width=4)
for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',): F=ImageFont.truetype(f,52)
b=D.textbbox((0,0),'PALAGIANELLO',font=F); D.text((256-(b[0]+b[2])/2,48-(b[1]+b[3])/2),'PALAGIANELLO',font=F,fill=(248,248,248)); im.save(O+'scritta_stazione_fs_c.png')
# misure finali: le normali solo dove servono
for q,c,k in (('calce',512,0),('terrapini',512,0),('masselli',512,0),('telone',512,256),('pannelli',512,256),('blocchi',512,256),('gradini',1024,256),('cassero',1024,256),('mattoni',512,0)):
    Image.open(O+q+'_c.png').resize((c,c),Image.LANCZOS).save(O+q+'_c.png'); f=O+q+'_n.png'
    if k: Image.open(f).resize((k,k),Image.LANCZOS).save(f)
    elif os.path.exists(f): os.remove(f)
