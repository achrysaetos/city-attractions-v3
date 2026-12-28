from pathlib import Path
import json
root=Path(__file__).parent
def read(p):return [l.split('\t')for l in (root/p).read_text().splitlines() if l.strip()]
sources={}
for p in (root/'shretail.pages').glob('*.json'):
 a=json.loads(p.read_text())
 if a['code']==200:sources[p.stem]=(a['url'],a['date'][:10],'Independent page')
for a in read('../../guides/log/requests.tsv'):
 if a[4]=='ok':sources[a[1]]=(a[3],a[0][:10],'Existing guide file')
for d,k,u,r,n in read('../../guides/future/received.tsv'):
 if r=='200':sources[k]=(u,d[:10],'Existing linked page')
disc=[];meta=[];flags=[]
for cat,n,k,txt,p in read('shretail.web'):
 u,d,src=sources[k]
 disc.append([cat,n,u,d,txt,p]);meta.append([k,n,src,u,d])
for k,a,t,s in read('shretail.action'):
 u=s if s.startswith('https://')or s=='-'else sources[s][0];flags.append([k,a,t,u])
for name,arr in [('discovery',disc),('sources',meta),('flags',flags)]:
 (root/('shretail.'+name+'.tsv')).write_text(''.join('\t'.join(r)+'\n'for r in arr))
 print(name,len(arr))
