"""Cross-check published branch identities on a differently weighted platform."""
from pathlib import Path
import csv,re,json
from collections import defaultdict
from urllib.parse import urlsplit
p=Path('agents/taipei/other/tcontext')
JP=('ty','ky','os')
out=defaultdict(dict)
method='https://tabelog.com/en/help/score'
seen=set()
for file in ['tabelog.csv','supplemental.csv']:
 if not (p/file).exists():continue
 for x in csv.DictReader((p/file).open(encoding='utf-8-sig',newline='')):
  c=x['city'];u=x['tabelog_url'];k=x['key']
  if not u:continue
  assert c in JP and k not in out[c] and u not in seen
  assert re.fullmatch(r'https://tabelog\.com/(osaka|tokyo|kyoto)/A[0-9]{4}/A[0-9]{6}/[0-9]{8}/',u),u
  seen.add(u)
  x['tabelog_reviewers']=int(x['tabelog_reviewers'].replace(',',''))
  x['tabelog_rating']=float(x['tabelog_rating'])
  assert 0<x['tabelog_rating']<=5 and x['tabelog_reviewers']>0
  x['batch']='Main sample'if file=='tabelog.csv'and k!='w368257'else 'Additional address check'
  out[c][k]=x
def extra(c,key):
 a=out.get(c,{}).get(key)
 if not a:return
 return [a['tabelog_url'],a['tabelog_rating'],a['tabelog_reviewers']]
def table():
 rows=[]
 for c in JP:
  places=json.load(open(f'release/{c}_final.json'))
  matched={x['key']for x in places if x['group'] in ('F','C')}
  top=[x['key']for x in places if x['key'] in matched][:5]
  assert all(k in out[c]for k in top)
  assert set(out[c])<=set(x['key']for x in places)
  for x in places:
   k=x['key']
   if k not in out[c]:continue
   v=out[c][k]
   assert x['name']==v['guide_name'] and (k in top)==(v['batch']=='Main sample')
   rows.append([c+'-'+k,dict(ty='Tokyo',ky='Kyoto',os='Osaka')[c],x['rank'],x['name'],v['batch'],x['source'],x['rating'],x['reviews'],'Yes'if x['rounded']else 'No',x['url'],v['tabelog_name'],v['tabelog_address'],f"{v['tabelog_rating']:.2f}",v['tabelog_reviewers'],v['tabelog_url'],v['caveat'],'2026-12-26',method])
 return rows
def importsites():
 from judgement import dictionary,write
 from official import valid
 for c in JP:
  names={p['key']:p for p in json.load(open('release/'+c+'_final.json'))}
  file,links=dictionary(c,'urls',True)
  for k,x in out[c].items():
   if names[k].get('site')or k in links:continue
   u=x['tabelog_url'];assert valid(u)==u,u
   links[k]=u
   print(c,k,names[k]['name'],u)
  write(file,[k+'|'+v for k,v in links.items()])
if __name__=='__main__':
 import sys
 print(len(table()),'Japanese listings checked')
 if 'add'in sys.argv:importsites()
