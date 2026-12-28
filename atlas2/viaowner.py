from v2 import *
from enrich import code_group
def proc(c,keys,write=False):
 recs=Path('release/'+c+'.added.json');current={x['key']:x for x in load(recs)}if recs.exists()else{}
 d=get_sources(c);m,_,ch=decisions(c)
 pairs={a:b for b in choose(c,d)for a in b['evidence']}
 links={}
 for gp in code_group(c):
  for a in wl_rows(gp):
   w='w'+str(a['id'])
   if w not in d or d[w].get('v')!=a.get('numRatings'):continue
   if a.get('tripadvisorNumRatings')and a.get('tripadvisorRating')and d[w].get('ta')==a['tripadvisorLocationId']:links[w]=a
 merge=[];roster=[]
 for path in sorted(Path('checks/officialproof').glob('w*.json')):
  q=load(path);k=q['k']
  if q['c']!=c or not q.get('id')or k not in links or keys and k not in keys:continue
  v=links[k];t=q['t']
  if t in current or k not in pairs:continue
  pp=pairs[k];root=pp['key']
  assert 't'+str(v['tripadvisorLocationId'])==t and not t in d and not t in m
  x=d[k]
  matched=next(a for a in q['ta']if re.search('-d'+t[1:]+'-',a))
  print(c,root,k,x['name'],x['addr'][:61],t,v['tripadvisorRating'],v['tripadvisorNumRatings'],matched[:151],pp['qualified'])
  z=make(c,t,x['name'],v['tripadvisorRating'],v['tripadvisorNumRatings'],(x['lat'],x['lon']),SOURCES['u'],x['url'],q['page'],v['date'],x['cat'],'t',addr=x['addr'],ownerProof=matched,identity=q['page'])
  assert z and t not in current and 'wanderlog.com/place/details/'in z['url'] and all(p['key'][0]!='t'for p in pp['pairs'])
  current[t]=z;merge.append(root+' '+t);roster.append([k,root,t,x['url'],q['page'],matched])
 if write and merge:
  dump(recs,list(current.values()))
  with open('edits/'+c+'.merge','a') as f:f.write('\n'+'\n'.join(merge)+'\n')
  with open('release/'+c+'.owner','a') as f:
   for r in roster:f.write('|'.join(r)+'\n')
if __name__=='__main__':
 proc(sys.argv[1],sys.argv[3:],'join'==sys.argv[2])

