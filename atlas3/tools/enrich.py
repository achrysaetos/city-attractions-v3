"""Attach the editorial comparison and straight-line reference points after the city ranks are locked."""
from model import *
ORIGINS={
 'sh':('w513764717','People’s Square'),
 'ty':('n11329319854','Tokyo'),
 'ky':('n267316272','Kyoto'),
 'os':('n7811929024','Namba'),
 'sz':('n6715085279','Civic Center'),
 'bj':('n6617849503','Wangfujing'),
 'tw':('n3495094870','Taipei Main'),
 'hk':('w248794172','Central'),
 'sg':('w743621008','City Hall')}
def reference(c):
 i,name=ORIGINS[c]
 y,x,station,osmid,loc=next(s for s in stations(c)if s[3]==i)
 u='https://www.openstreetmap.org/'+{'n':'node','w':'way'}[i[0]]+'/'+i[1:]
 return dict(lat=y,lon=x,osm=i,name=name,station=station,local=loc,url=u)
@lru_cache(1)
def corpus():
 f=root/'builds/proofs/guide-data.json'
 return read(f)if f.is_file()else {}
def add_context(c,obj,strict=False):
 data=corpus()
 bykey={p['key']:p for p in obj['rows']}
 a=reference(c);obj['meta']['origin']=a
 for p in bykey.values():
  p['range']=round(distance((a['lat'],a['lon']),(p['lat'],p['lon'])))
 if c not in data.get('cities',{}):assert not strict,c;return
 records={x['k']:x for x in data['places']if x['z']and x['c']==c}
 if records.keys()!=bykey.keys():
  assert not strict,(c,'Regenerate the guide comparison before export',set(records)^set(bykey))
  return
 s=data['cities'][c]
 papers=set(i for q in records.values()for i in q['h'])
 byout={z['k']:z for z in data['places']if z['c']==c and not z['z']and z['g']=='A'}
 walkid={r['title']:j for j,r in enumerate(obj['meta']['routes'])}
 notes={}
 for k,n,local,routes,note in tsv(root/'context'/f'{c}.tsv'):
  if k not in byout and not strict:continue
  assert k in byout and k not in bykey and k not in notes,(c,k,n)
  d=byout[k]
  assert d['h']and d['r'] and d['d'] in ('Review threshold','Visitor test','Other guide lead','Unconfirmed pin'),(c,k,d['d'])
  walks=[walkid[t]for t in routes.split('|')]
  assert walks and len(walks)==len(set(walks))
  pubs0=sorted(d['h'],key=lambda i:(data['src'][c][i]['modified'] or data['src'][c][i]['published'] or '0000',i),reverse=True)
  lead=list({data['src'][c][i]['family']:i for i in pubs0[::-1]}.values())
  order=[i for i in pubs0 if i in lead]+[i for i in pubs0 if i not in lead]
  assert len(lead)==len(d['f'])
  papers.update(order)
  notes[k]=dict(k=k,name=n,local=local,walks=walks,note=note,reason=d['r'],group=d['d'],extra=[d['n'],d['l']],n=len(lead),links=order,rating=d['t'],count=d['v'],url=d['u'],source=d['w'])
 obj['meta']['contexts']=sorted(notes.values(),key=lambda x:x['name'].casefold())
 if strict:assert notes,(c,'missing walk context')
 pubs={i:v for i,v in data['src'][c].items()if i in papers}
 assert len(pubs)==len(papers)
 assert all(item['url'].startswith(('http://','https://'))for item in pubs.values())
 obj['meta']['study']=dict(total=s['n'],families=len(s['pub']),publishers=s['top'],register=pubs,overlap=s['stats'][4],multi=s['stats'][5],common=s['stats'][6])
 for k,p in bykey.items():
  e=records[k]
  if strict:
   assert e['i']==p['rank']and e['n']==p['name']and e['t']==p['rating']and e['g']==p['group'],(c,k)
  evidence={pubs[i]['family']for i in e['h']}
  assert sorted(evidence)==e['f']
  order=sorted(e['h'],key=lambda i:(pubs[i]['modified']or pubs[i]['published']or'0000',i),reverse=True)
  first=[]
  for i in order:
   if not any(pubs[j]['family']==pubs[i]['family']for j in first):first.append(i)
  links=first+[i for i in order if i not in first]
  p['guides']=dict(links=links,families=len(evidence),origin=e['d'],because=e['r'],related=e['j'],body=e['add'],recent=any(pubs[i]['ageClass']=='2024–26'for i in links),beyond=bool(evidence-set(s['top'])))
 assert sum(p['guides']['beyond']for p in bykey.values())==s['stats'][6]
if __name__=='__main__':
 for c in names:
  f=root/'final'/f'{c}.json'
  if not f.is_file():continue
  o=read(f);add_context(c,o)
  r=o['rows'];s=o['meta'].get('study',{})
  print(c,len(r),s.get('overlap'),s.get('families'),s.get('publishers'),o['meta']['origin']['name'],sum(p['range']>20000 for p in r),[p['name']for p in r[:10]if p['range']>20000])
