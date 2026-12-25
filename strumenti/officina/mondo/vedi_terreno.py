import sys; sys.path.insert(0,'/opt/lavoro/mondo')
from comune import *
import rasterio; from rasterio.warp import transform; from scipy.ndimage import map_coordinates
from PIL import Image,ImageDraw
d=rasterio.open('/opt/lavoro/geo/tin/e45015_s10/e45015_s10.tif'); A=d.read(1); T=~d.transform
def quote(X,Z):
    lon=LON0+X.ravel()/KX; lat=LAT0-Z.ravel()/KZ; E,N=transform('EPSG:4326',d.crs,lon,lat); E=np.array(E);N=np.array(N); c=T.a*E+T.b*N+T.c; r=T.d*E+T.e*N+T.f
    r0,c0=int(r.min())-3,int(c.min())-3; r1,c1=int(r.max())+4,int(c.max())+4
    return map_coordinates(A[r0:r1,c0:c1].astype(float),[r-.5-r0,c-.5-c0],order=3).reshape(X.shape)
x=np.arange(-900,1101,4.); z=np.arange(-1300,901,4.); X,Z=np.meshgrid(x,z); H=quote(X,Z)
gz,gx=np.gradient(H,4.); n=1/np.sqrt(gx**2+gz**2+1); s=(-gx*-.6+-gz*-.6+.55*1)*n; im=np.clip(120+140*s,0,255).astype('uint8')
im=Image.fromarray(im).convert('RGB').resize((1000,1100)); dr=ImageDraw.Draw(im); k=1000/2001
for p in json.load(open('/home/user/chatbotai/game/src/mappa.json'))['edifici']: dr.polygon([((a+900)*k,(b+1300)*k) for a,b in p['p']],outline=(255,60,60))
im.save('/tmp/gta/rilievo.png')
for zz in (-600,-400,-250,-100,0,200): print(zz,[round(float(v)) for v in quote(np.arange(-700,0,40.),np.full(18,float(zz)))])
# quote puntuali della carta: confronto
P=[]
for f in ctr(1):
    a=f['attributes']; t=(a['TEXTSTRING'] or '').strip()
    if a['LAYER']!='56110000': continue
    try: v=float(t)
    except: continue
    r=np.array([m(*q[:2]) for q in f['geometry']['rings'][0]]); P.append((*r.mean(0),v))
P=np.array(P); e=P[:,2]-quote(P[:,0],P[:,1]); print('punti',len(P),'scarto medio',e.mean().round(2),'dev',e.std().round(2),'mediana',np.median(e).round(2),'max',np.abs(e).max().round(1)); ok=np.abs(e-np.median(e))<8; print(ok.sum(),e[ok].std().round(2)); np.save('quote.npy',P)
