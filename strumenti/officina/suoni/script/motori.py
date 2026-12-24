import sys,numpy as np
sys.path.insert(0,'/opt/lavoro/suoni/script');from foglio import leggi
from scipy.signal import stft,butter,sosfiltfilt
SR=32000
def traccia(x,lo,hi,win=.2,hop=.01,N=140,salto=2):
    n=int(win*SR);h=int(hop*SR);f,t,Z=stft(x,SR,nperseg=n,noverlap=n-h,nfft=2**16 if n<2**16 else None)
    S=np.log1p(200*abs(Z)/ (abs(Z).max()+1e-9));k0=np.searchsorted(f,3000);S=S[:k0]
    from scipy.ndimage import uniform_filter1d
    S=S-uniform_filter1d(S,int(60/(f[1])),axis=0);g=np.geomspace(lo,hi,N);C=np.zeros((N,S.shape[1]))
    for q in range(1,13):
        i=np.round(g*q/f[1]).astype(int);ok=i<k0;C[ok]+=S[i[ok]]/q**.35
        i=np.round(g*(q-.5)/f[1]).astype(int);ok=i<k0;C[ok]-=.5*S[i[ok]]/q**.35
    D=C.copy();B=np.zeros(C.shape,int)
    for j in range(1,C.shape[1]):
        best=np.full(N,-1e9);arg=np.zeros(N,int)
        for d in range(-salto,salto+1):
            v=np.full(N,-1e9);a=max(0,-d);b=min(N,N-d);v[a:b]=D[a+d:b+d,j-1]-abs(d)*.12*C.std();m=v>best;best[m]=v[m];arg[m]=(np.arange(N)+d)[m]
        D[:,j]+=best;B[:,j]=arg
    p=np.zeros(C.shape[1],int);p[-1]=D[:,-1].argmax()
    for j in range(C.shape[1]-1,0,-1):p[j-1]=B[p[j],j]
    return t,uniform_filter1d(g[p],7)
if __name__=='__main__':
    for a in sys.argv[1:]:
        i,lo,hi=a.split(',');x=leggi(f'/opt/lavoro/suoni/grezzi/{i}.wav',SR);t,f=traccia(x,float(lo),float(hi))
        print(i,' '.join(f'{v:.0f}' for v in f[::max(1,len(f)//40)]))
