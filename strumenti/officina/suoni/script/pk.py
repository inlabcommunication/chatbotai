import sys;sys.path.insert(0,'/opt/lavoro/suoni/script')
import numpy as np;from foglio import leggi
from scipy.signal import find_peaks
for a in sys.argv[1:]:
    i,w,*T=a.split(',');x=leggi(f'/opt/lavoro/suoni/grezzi/{i}.wav',8000);w=float(w)
    for t in T:
        t=float(t);s=x[int(t*8000):int((t+w)*8000)];S=abs(np.fft.rfft(s*np.hanning(len(s)),2**16));f=np.arange(len(S))/8.192;m=(f>12)&(f<700);S=np.where(m,S,0)*np.sqrt(f+20);S/=S.max()
        p,_=find_peaks(S,height=.1,distance=int(8.192*8));p=sorted(p[np.argsort(-S[p])][:9]);print(i,t,' '.join(f'{f[k]:.0f}:{S[k]:.1f}' for k in p))
