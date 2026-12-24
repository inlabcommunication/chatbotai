"""Corregge i colori dei modelli gia' impacchettati guardando le foto vere, senza rifare le texture: python3 strumenti/ritocca_colori.py
Ogni voce: modello -> materiale -> (r,g,b) lineare; se il materiale ha una texture il colore la moltiplica (puo' passare 1). Si puo' ripetere: i valori sono assoluti. Va rilanciato dopo aver ricostruito uno di questi modelli."""
import json,base64,struct,os
QUI=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','risorse','luoghi')
COLORI={
 'padel':{'sintetico':(1.5,3.1,2.05),'sinteticov':(5.6,1.45,1.6),'rosso':(.50,.012,.014),'telaio':(.012,.012,.014),'verdeferro':(.014,.015,.016),'reteverde':(.35,.35,.4)}, # campi azzurri, bordo rosso vivo, prato sintetico oliva, ferro nero
 'chiesa_rosario':{'ch_vela':(.62,.72,.92)}} # la vela oggi e' grigio scuro, non piu' marrone
def fai(n,C):
    f=os.path.join(QUI,n+'.json'); t=open(f,encoding='utf8').read(); j=json.loads(t); b=base64.b64decode(j['dati']); L=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+L]); resto=b[20+L:]
    for m in g['materials']:
        if m['name'] in C: p=m['pbrMetallicRoughness']; p['baseColorFactor']=[*C[m['name']],(p.get('baseColorFactor') or [1,1,1,1])[3]]
    s=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); b=b[:8]+struct.pack('<I',20+len(s)+len(resto))+struct.pack('<I',len(s))+b[16:20]+s+resto
    j['dati']=base64.b64encode(b).decode(); open(f,'w',encoding='utf8').write(json.dumps(j,ensure_ascii=False,separators=(',',':'))); print(n,len(C),'colori')
if __name__=='__main__':
    for n,C in COLORI.items(): fai(n,C)
