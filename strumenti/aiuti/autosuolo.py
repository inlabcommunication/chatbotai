# Rifa' il suolo del gioco ogni volta che cambiano i 'suoli' delle schede (aspetta che restino fermi 40 s). Un solo processo, a bassa priorita'.
import subprocess,json,hashlib,time,os,sys
R=os.path.abspath(os.path.dirname(__file__)+'/../..'); P='/tmp/gta'; os.makedirs(P,exist_ok=True); F=P+'/suolo_fatto.sha'; PY=sys.executable; prec=None
def sha():
    try: s=json.loads(subprocess.run(['node','strumenti/mondo/schede_json.mjs'],capture_output=True,text=True,check=True,cwd=R,timeout=30).stdout)
    except Exception: return None
    return hashlib.sha256(json.dumps(s['suoli'],sort_keys=True).encode()).hexdigest()
if not os.path.exists(F): open(F,'w').write(sha() or '')
while True:
    h=sha()
    if h and h==prec and h!=open(F).read():
        t=time.time(); ok=all(subprocess.run(['nice','-n','5',PY,'-I',*c],cwd=R,stdout=open(P+'/autosuolo_log.txt','a'),stderr=subprocess.STDOUT).returncode==0 for c in (['strumenti/mondo/suolo.py'],['strumenti/mondo/esporta.py','suolo']))
        open(F,'w').write(h); print(time.strftime('%H:%M:%S'),'suolo rifatto' if ok else 'ERRORE suolo (vedi /tmp/gta/autosuolo_log.txt)',round(time.time()-t),'s',flush=True)
    prec=h; time.sleep(20)
