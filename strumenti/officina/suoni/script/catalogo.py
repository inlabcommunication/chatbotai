import sys,glob,os,subprocess
sys.path.insert(0,'/opt/lavoro/suoni/script')
from cerca import I,ok
R=[]
for f in glob.glob('/opt/lavoro/suoni/grezzi/*.wav'):
    k=os.path.basename(f)[:-4];x=I.get(k)
    if not x or not ok(x):print('NO',k);continue
    R.append((x['l'].split(',')[0][:16],k,'%.0f'%(os.path.getsize(f)/88200),x['t'][:34]))
c=None
for l,k,d,t in sorted(R):
    if l!=c:print('\n#'+l,end=' ');c=l
    print(f'{k}/{d}/{t}',end=' ; ')
