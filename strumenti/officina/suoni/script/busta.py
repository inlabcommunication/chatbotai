import sys,numpy as np
sys.path.insert(0,'/opt/lavoro/suoni/script')
from foglio import leggi; from cerca import I
C=' .:-=+*#%@'
for i in sys.argv[1:]:
    x=leggi(f'/opt/lavoro/suoni/grezzi/{i}.wav',32000);d=len(x)/32000;h=len(x)//60;e=np.array([abs(x[k*h:k*h+h]).max() for k in range(60)]);p=e.max();s=''.join(C[int(np.clip((20*np.log10(a/p+1e-6)+40)/40*9,0,9))] for a in e)
    S=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/32000);print(f'{i} {d:.1f}s pk{p:.2f} c{(S*f).sum()/S.sum():.0f} |{s}|',I[i]['t'][:20],'|',I[i]['d'][:70])
