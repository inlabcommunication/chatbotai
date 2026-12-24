import json,glob,re,sys
a=[]
for f in glob.glob('acg_*.json'):
    d=json.load(open(f)); a+=d['foundAssets']
print('acg',len(a)); 
from collections import defaultdict
g=defaultdict(list)
for x in a: g[re.sub(r'\d+[A-Z]?$','',x['assetId'])].append(x['assetId'])
for k in sorted(g): print(k,len(g[k]),' '.join(sorted(set(re.sub(r'^\D+','',i) for i in g[k])))[:200])
