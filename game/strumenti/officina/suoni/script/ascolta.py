import sys,glob,os,json
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=3)
F=json.load(open('/home/user/chatbotai/game/strumenti/suoni/frasi.json'))
for f in sorted(sys.argv[1:]):
    s,i=m.transcribe(f,language='it',beam_size=1);n=os.path.basename(f)[:-4];g,k=n.rsplit('_',1);print(n,f'{i.duration:.1f}',F[g][int(k)][:2],'=>',' '.join(x.text for x in s))
