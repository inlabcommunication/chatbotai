# Riscrive crediti/persone.json dall'elenco delle persone. Dalla cartella game: python3 strumenti/persone/persone_crediti.py
import json, glob, sys
sys.path.insert(0, 'strumenti/blender'); from persone_elenco import ELENCO
L = {}
for f in glob.glob('/opt/lavoro/mpfb/dati/packs/*.json'): L.update(json.load(open(f)))
uso = {}
for n, c in ELENCO.items():
    for i in [c['pelle'], 'low-poly', 'eyelashes01', 'eyebrow%03d' % c.get('sopracciglia', 1)] + ([c['capelli']] if c.get('capelli') else []) + [v['id'] for v in c['vesti']]: uso.setdefault(i, []).append(n)
out = [dict(nome='MakeHuman / MPFB: corpo di base, bersagli del viso, pesi delle ossa', autore='MakeHuman Community', licenza='CC0', url='https://static.makehumancommunity.org/mpfb.html', modifiche='corpi generati con misure nostre, ridotti e uniti in un solo atlante', file='risorse/persone/')]
for i in sorted(uso): v = L.get(i, {}); out.append(dict(nome=i, autore=v.get('author') or 'MakeHuman Community', licenza=v.get('license') or 'CC0', url=v.get('source') or 'http://www.makehumancommunity.org/', modifiche="ricolorato, ridotto, unito all'atlante della persona", file=', '.join('risorse/persone/%s.json' % x for x in uso[i])))
json.dump(out, open('crediti/persone.json', 'w'), ensure_ascii=False, indent=1); print(len(out), {o['licenza'] for o in out}, [i for i in uso if i not in L])
