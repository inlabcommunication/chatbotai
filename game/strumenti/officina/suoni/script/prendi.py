import sys,subprocess,os,concurrent.futures as C
sys.path.insert(0,'/opt/lavoro/suoni/script');from cerca import I,ok
ids=sys.argv[1:];G='/opt/lavoro/suoni/grezzi/'
def f(i):
    if os.path.exists(G+i+'.wav'):return
    assert ok(I[i]),i
    subprocess.run(['curl','-sLf','-o',G+i+'.wav',f'https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{I[i]["s"]}/{i}.wav'])
with C.ThreadPoolExecutor(10) as p:list(p.map(f,ids))
