import json
d=json.load(open('ph_tex.json')); print(len(d))
for k,v in sorted(d.items()): print(k,'|',','.join(v['categories']),'|',v.get('dimensions') and [round(q/1000,2) for q in v['dimensions']])
