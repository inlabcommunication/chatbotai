import json,csv,re,sys
D='/opt/lavoro/suoni/fsd/'
I={}
for s in('dev','eval'):
    m=json.load(open(D+s+'_clips_info_FSD50K.json'))
    for r in csv.reader(open(D+s+'.csv')):
        if r[0] in m: x=m[r[0]];I[r[0]]=dict(s=s,l=r[1],t=x['title'],d=re.sub('<[^>]*>|\s+',' ',x['description']),lic=x['license'],u=x['uploader'],tags=' '.join(x['tags']))
ok=lambda x:'publicdomain' in x['lic'] or re.search(r'licenses/by/',x['lic'])
if __name__=='__main__':
    for q in sys.argv[2:]:
        lab,_,re_=q.partition('~');print('##',q);n=0
        for k,x in I.items():
            if ok(x) and (not lab or lab in x['l'].split(',')) and (not re_ or re.search(re_,x['t']+' '+x['tags']+' '+x['d'],re.I)):
                print(k,'0' if 'publicd' in x['lic'] else 'B',x['t'][:55],'|',x['l'].split(',')[0][:24],'|',x['d'][:int(sys.argv[1])]);n+=1
                if n>=22:break
