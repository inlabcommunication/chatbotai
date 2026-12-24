import sys,numpy as np
sys.path.insert(0,'/opt/lavoro/suoni/script');from foglio import leggi
from cerca import I
from scipy.signal import find_peaks
for i in sys.argv[1:]:
    x=leggi(f'/opt/lavoro/suoni/grezzi/{i}.wav',8000);x=x[:8000*8]
    n=2**17;S=abs(np.fft.rfft(x*np.hanning(len(x)),n));f=np.arange(len(S))*8000/n;m=(f>8)&(f<420);S=S/S[m].max()
    p,_=find_peaks(np.where(m,S,0),height=.06,distance=int(4*n/8000));p=p[np.argsort(-S[p])][:12];print(i,I[i]['t'][:28],' '.join(f'{f[k]:.1f}:{S[k]:.2f}' for k in sorted(p)))
