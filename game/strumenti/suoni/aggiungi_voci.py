# Battute aggiunte dopo: mette in risorse/suoni/voci2.mp3 i gruppi di frasi.json che mancano in indice.json (prima si fanno i wav con voci.py <gruppi>).
# Python di /opt/lavoro/suoni/venv. costruisci.py rifa' tutto da capo e le mette insieme alle altre: allora questo non serve.
import json, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import costruisci as c
F = json.load(open(c.G + 'strumenti/suoni/frasi.json')); J = json.load(open(c.O + 'indice.json')); nuove = [k for k in F if k not in J['suoni'] or J['suoni'][k][0][0] == 'voci2.mp3']
c.voci(); d = c.scrivi_file('voci2.mp3', [(f'{k}#{i}', x) for k in nuove for i, x in enumerate(c.VOC[k])], 64)
for k in nuove: J['suoni'][k] = [['voci2.mp3', *d[f'{k}#{i}']] for i in range(len(c.VOC[k]))]; J['testi'][k] = [r[1] for r in F[k]]
json.dump(J, open(c.O + 'indice.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(len(nuove), 'gruppi')
