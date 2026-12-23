"""Toglie i gradini delle curve di livello dove il terreno e' dolce (paese e strade), lascia vivi i dirupi. Riscrive dtm.npz (una volta sola: tiene l'originale in dtm_grezzo.npz)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from comune import *; import pickle,shutil
from scipy.ndimage import gaussian_filter,maximum_filter
if not os.path.exists(LAV+'dtm_grezzo.npz'): shutil.copy(LAV+'dtm.npz',LAV+'dtm_grezzo.npz')
d=np.load(LAV+'dtm_grezzo.npz'); H=d['H'].astype(float); S=float(d['S']); gz,gx=np.gradient(gaussian_filter(H,1.2),S); p=np.hypot(gx,gz); ripido=gaussian_filter(maximum_filter(p,5),1.5)
w=np.clip((.42-ripido)/.22,0,1); L1=gaussian_filter(H,1.3); L2=gaussian_filter(H,3.2); w2=np.clip((.2-ripido)/.12,0,1); N=H*(1-w)+w*(L1*(1-w2)+L2*w2)
np.savez_compressed(LAV+'dtm.npz',H=N.astype('f4'),X0=d['X0'],Z0=d['Z0'],S=d['S'])
import comune; archi,_=pickle.load(open(LAV+'archi.pkl','rb'))
def prova(nome):
    comune._d=None; G=[];C=[]
    if nome=='prima':
        comune._d=(H,float(d['X0']),float(d['Z0']),S)
    for a in archi:
        if a['t']['highway'] not in('residential','tertiary','primary'): continue
        l=a['l']; s=np.arange(0,l.length,5.); 
        if len(s)<4: continue
        q=shapely.get_coordinates([l.interpolate(x) for x in s]); h=comune.quota(q[:,0],q[:,1]); g=np.diff(h)/5; G+=list(abs(g)); C+=list(abs(np.diff(g)))
    print(nome,'pendenza strade %',np.percentile(np.array(G)*100,[50,90,97,99.5]).round(1),'salti di pendenza %',np.percentile(np.array(C)*100,[50,90,99]).round(1))
import shapely; prova('prima'); prova('dopo'); print('differenza max/mediana m',abs(N-H).max().round(2),np.median(abs(N-H)).round(2))
