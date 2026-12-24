# foglio di spettrogrammi: foglio.py out.jpg id...
import sys,subprocess,numpy as np
from scipy.signal import stft
from PIL import Image,ImageDraw
sys.path.insert(0,'/opt/lavoro/suoni/script')
def leggi(p,sr=32000):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32)
def spett(x,sr,w,h,fmax):
    n=1024 if fmax>4000 else 4096
    if len(x)<n*2:x=np.pad(x,(0,n*2-len(x)))
    f,t,Z=stft(x,sr,nperseg=n,noverlap=int(n*.75));S=20*np.log10(abs(Z)+1e-7);k=np.geomspace(60,fmax,h) if fmax>4000 else np.linspace(0,fmax,h)
    S=S[np.searchsorted(f,k).clip(0,len(f)-1)][::-1];S=S[:,np.linspace(0,S.shape[1]-1,w).astype(int)]
    return ((S+90)/75).clip(0,1)*255
if __name__=='__main__':
    from cerca import I
    out=sys.argv[1];fmax=float(sys.argv[2]);ids=sys.argv[3:];W,H=300,110;C=5
    im=Image.new('L',(W*C,(H+16)*(-(-len(ids)//C))),40);d=ImageDraw.Draw(im)
    for n,i in enumerate(ids):
        x=leggi('/opt/lavoro/suoni/grezzi/'+i+'.wav' if '/' not in i else i);X,Y=n%C*W,n//C*(H+16)
        im.paste(Image.fromarray(spett(x,32000,W-4,H,fmax).astype('uint8')),(X,Y+14))
        e=abs(x);q=e[:len(e)//(W-4)*(W-4)].reshape(W-4,-1).max(1) if len(e)>W else [0]*(W-4)
        for k,v in enumerate(q):d.line([(X+k,Y+14+H),(X+k,Y+14+H-int(v*30))],fill=255)
        d.text((X,Y+1),f"{i.split('/')[-1]} {len(x)/32000:.1f}s "+(I[i]['t'][:30] if i in I else ''),fill=255)
    im.save(out,quality=85)
