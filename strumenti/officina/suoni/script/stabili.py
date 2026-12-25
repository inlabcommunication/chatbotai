import sys,numpy as np
sys.path.insert(0,'/opt/lavoro/suoni/script')
from foglio import leggi; from cerca import I
SR=32000
# f0 per autocorrelazione sommata a finestre di .25s: stampa f0 (Hz), chiarezza, livello
def f0(x,lo=16,hi=260):
    x=x-x.mean();n=len(x);F=np.fft.rfft(x*np.hanning(n),4*n);f=np.fft.rfftfreq(4*n,1/SR);P=abs(F)**.8;P[f>2500]=0;a=np.fft.irfft(P);a=a/a[0];l=np.arange(int(SR/hi),int(SR/lo));k=l[a[l].argmax()];
    c=[(SR/j,a[j]) for j in l[1:-1] if a[j]>a[j-1] and a[j]>=a[j+1] and a[j]>.8*a[k]]
    return c[0] if c else (SR/k,a[k])
if __name__=='__main__':
    for i in sys.argv[1:]:
        x=leggi(f'/opt/lavoro/suoni/grezzi/{i}.wav',SR);d=len(x)/SR;o=[];w=int(.5*SR);p=max(.5,d/16)
        for t in np.arange(0,d-.5,p):
            s=x[int(t*SR):int(t*SR)+w]
            if len(s)<w:break
            a,b=f0(s);o.append(f'{t:.1f}:{a:.0f}/{b*100:.0f}/{20*np.log10(s.std()+1e-6):.0f}')
        print(i,I[i]['t'][:24],' '.join(o))
