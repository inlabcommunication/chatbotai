# misura dei file finiti: per ogni pezzo durata, picco, media, centro dello spettro, fischi (riga piu alta sul contorno)
import json,sys,numpy as np
sys.path.insert(0,'/opt/lavoro/suoni/script');from foglio import leggi
O='/home/user/chatbotai/game/risorse/suoni/';J=json.load(open(O+'indice.json'));F={}
V=[(k+'#%d'%i,v) for k,l in J['suoni'].items() for i,v in enumerate(l)]+[(k,v) for k,v in J['cicli'].items()]
def r(k,v):
    if v[0] not in F:F[v[0]]=leggi(O+v[0],32000)
    y=F[v[0]];o=int(np.argmax(abs(y[:9600])))-3200;x=y[int(v[1]*32000)+o:][:int(v[2]*32000)];S=abs(np.fft.rfft(x*np.hanning(len(x))))**2;f=np.fft.rfftfreq(len(x),1/32000);e=np.convolve(x**2,np.ones(1600)/1600,'same');b=lambda a,c:10*np.log10(S[(f>=a)&(f<c)].sum()/S.sum()+1e-9)
    return f"{k} {v[2]:.2f}s pk{20*np.log10(abs(x).max()+1e-6):.0f} rms{20*np.log10(x.std()+1e-6):.0f} c{(S*f).sum()/S.sum():.0f} B{b(0,200):.0f} M{b(200,2000):.0f} A{b(2000,16000):.0f} buchi{(e<e.max()*1e-4).mean()*100:.0f}%"
p=sys.argv[1] if len(sys.argv)>1 else ''
R=[r(k,v) for k,v in V if p in k and not k.split('_')[0] in('ehi','scusa','aiuto','ciao','grazie','strada','attento','ladro','guida','chiama','basta','sfida','cc','radio')]
print('\n'.join(' || '.join(R[i:i+3]) for i in range(0,len(R),3)))
