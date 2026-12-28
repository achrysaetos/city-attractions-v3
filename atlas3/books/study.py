"""Explain the two directions of the guide challenge. Hold the shortlists fixed.
After matching, all revisions must agree with the decision ledger.
"""
from reconcile import *
from low import assess
import html,base64
sys.path.insert(0,str(ROOT/'tools'))
from review import failure
BUILD=ROOT/'builds'
CHANGES=['Guide discovery','Guide reconsideration','Joint reconsideration','Independent check','Removed']
def stats(b,brief=False):
 c=b.c;cfg=b.manifest
 initial=b.picks
 final={x['key']:x for x in js(ROOT/f'final/{c}.json')['rows']}
 active={x['key']:x for x in js(ROOT/f'candidate/{c}.json')}
 alias={o['key']:k for k,x in active.items()for o in x['obs']}
 def resolve(k):return k if k in active else alias.get(k,k)
 assert len(final)<=500
 changes={k:(flag,r)for k,flag,r in rows(b.path/'decisions.tsv')}
 cases={k:(n,r)for k,n,r in rows(b.path/'cases.tsv')}
 assert set(changes)==set(final)^set(initial),(c,set(changes)^(set(final)^set(initial)))
 assert all(k in b.pool for k in final),(c,set(final)-set(b.pool))
 for k,(code,why)in changes.items():
  assert code in CHANGES and why and (code=='Removed')==(k not in final),(k,code)
  if code=='Guide discovery':assert k not in b.original and k not in b.prior_evidence,(k,code)
  if 'reconsideration' in code:assert k in b.original or k in b.prior_evidence,(k,code)
 misses={resolve(k):text for home in (ROOT/'blind'/c/'team',ROOT/'staging')for suffix in ('reject','drop')for j,text in rows(home/f'{c}.{suffix}.tsv')for k in j.split()}
 pubs={k:{z:x[z]for z in ('family','publisher','title','url','role','language','ageClass','published','modified')}for k,x in b.guides.items() if k in b.real}
 families=lambda ids:{pubs[i]['family']for i in ids}
 counts=Counter(x['family'] for x in pubs.values())
 leaders=sorted(counts,key=lambda x:(-counts[x],x))[:2]
 allhits=b.extended()
 possible={(k,b.named[i]['guide'])for k,vs in b.direct.items()for v in vs for i in b.units[v]}|{(row['key'],row['guide'])for row in b.supplement()}
 assert set(b.scope)<=possible,(c,set(b.scope)-possible)
 assert not any(g in allhits.get(k,set()) for k,g in b.scope)
 graded=set(initial)|set(final)
 for k in graded:
  assert not [v for v in b.direct[k]if v not in b.touched],(c,k,b.direct[k])
 named=defaultdict(set);added=defaultdict(dict);rel=defaultdict(set)
 orig={k:sorted(allhits.get(k,())) for k in initial}
 for k,ids in sorted(allhits.items()):
  key=resolve(k)
  if key!=k and key in final:
   assert k not in initial,(k,key)
   for v in b.direct[k]:assert v in b.touched,(c,k,v)
  named[key].update(b.articles(k))
 for z in b.supplement():
  if z['flag']=='=':added[resolve(z['key'])][z['guide']]=z['note']
 for v in b.units:
  if not b.fam[v] or b.rel[v]!='~'or v not in b.touched:continue
  k=b.key[v]
  if k in graded and not allhits.get(k) and b.title[v]:rel[k].add(b.title[v])
 exceptions=defaultdict(dict)
 for (k,i),why in b.scope.items():
  if k in graded:
   exceptions[k][i]=why
 def detail(k):
  return sorted(named[k]|set(added[k]))
 samp=assess(b)
 assert all(s['why']for s in samp.values()),(c,'sample unfinished')
 data=[]
 for k,x in {**initial,**final}.items():
  live=k in final;g=x['group']; pr=x['proof'][0]
  code,why=changes.get(k,('Kept',''))
  if code in ('Guide discovery','Guide reconsideration','Joint reconsideration'):assert detail(k),(c,k)
  if k in initial:assert x['group']==initial[k]['group'],(c,k,'group')
  data.append(dict(k=k,n=x['name'],l=x.get('native',''),c=c,g=g,b=k in initial,z=live,o=initial.get(k,{}).get('rank',0),i=final.get(k,{}).get('rank',0),d=code,r=why,y=x['why'],a=x['area'],h=detail(k),f=sorted(families(detail(k))),hh=sorted(b.articles(k))if k in initial else sorted(named[k]),orig=orig.get(k,[]),add=added[k],t=x['rating'],q=round(x['avg'],5),v=x['shown'],w=pr['source'],u=pr['url'],s=x['site'],m=x['map'],j=sorted(rel[k])[:6],scope=exceptions.get(k,{}),e=x['band'],p=x['priority']))
  if not live:assert code=='Removed'
 # Bring through all directly linked area records, multiple-family records and handpicked examples.
 for k in sorted(set(named)|set(added)):
  if k in graded or not detail(k) or k not in active:continue
  x=active[k];g=x['g'];fam=families(detail(k))
  if (g!='A' and len(fam)<2 and k not in cases) or g not in GROUPS:continue
  n,custom=cases.get(k,(x['name'],''))
  if x['state']=='Below':reason=failure(c,g,x['obs']);st='Review threshold'
  elif x['state']=='Unlocated':reason='The public visit point still needs confirmation.';st='Unconfirmed pin'
  elif x['state']=='Review':reason=misses.get(k,'');st='Visitor test'
  else:reason='The current location or visitor access needs another check.';st='Access or scope'
  assert reason or custom,(c,k)
  reason=custom if custom and st=='Visitor test'else ' '.join(i for i in (custom,reason) if i)
  pr=sorted(x['obs'],key=lambda i:(-i['v'],i['key']))[0]
  data.append(dict(k=k,n=n,l=x['native']if x['native']!=n else'',c=c,g=g,b=False,z=False,o=0,i=0,d=st,r=reason,y='',a=x.get('area',''),h=detail(k),f=sorted(fam),hh=sorted(named[k]),orig=[],add=added[k],t=x['r'],q=round(x['q'],5),v=pr.get('shown')or f"{x['v']:,}",w=pr['source'],u=pr['url'],s='',m='',j=[],e=x['band'],p=''))
 for k,(n,note) in cases.items():
  if k not in b.units:continue
  ids=sorted({b.named[i]['guide'] for i in b.units[k] if b.named[i]['guide']in b.real})
  assert ids and b.rel[k]!='=',(c,k)
  data.append(dict(k=k,n=n,l='',c=c,g=k[0],b=False,z=False,o=0,i=0,d='Other guide lead',r=note,y='',a='',h=ids,f=sorted(families(ids)),hh=ids,orig=[],add={},t=None,q=None,v='',w='',u='',s='',m='',j=[],e='',p=''))
 assert not set(cases)-{x['k']for x in data},(c,set(cases)-{x['k']for x in data})
 old=[x for x in data if x['b']];now=[x for x in data if x['z']]
 agree=lambda x:len(x['h'])>0
 totals=[len(old),sum(bool(x['hh'])for x in old),sum(bool(x['orig'])for x in old),len(now),sum(agree(x)for x in now),sum(len(x['f'])>=2 for x in now),sum(bool(set(x['f'])-set(leaders))for x in now),sum(any(pubs[i]['ageClass']=='2024–26' for i in x['h'])for x in now)]
 print(c,totals,'other leads',len(data)-len(graded),'changes',len(changes),flush=True)
 assert sum(agree(x)for x in now)+sum(not x['h']for x in now)==len(final)
 profile=dict(name=CITIES[c],n=len(b.real),mentions=sum(r['guide']in b.real for r in b.named.values()),pub=counts,top=leaders,roles=cfg['roles'],lang=cfg['language'],vintage=cfg['vintage'],seal=cfg['sealed'][:10],sample=len(samp),scope=sum(1 for x in b.units if b.fam[x]),stats=totals)
 return profile,pubs,data
def build(cs):
 groups={};pubs={};data=[]
 for c in cs:
  b=Review(c)
  groups[c],pubs[c],items=stats(b);data.extend(items)
 dossier=dict(cities=groups,src=pubs,places=data,labels=GROUPS,version=os.environ.get('ATLAS_EDITION_DATE') or stamp()[:10])
 save(BUILD/'proofs/guide-data.json',dossier)
 page=(BASE/'study.html').read_text().replace('DATASET',json.dumps(dossier,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
 for key in ('dmsans','newsreader'):
  q=ROOT.parent/'atlas2/fonts'/key
  page=page.replace(key+'_font',base64.b64encode(q.with_suffix('.ttf').read_bytes()).decode()).replace(key+'_lic',html.escape(q.with_suffix('.txt').read_text()))
 (BUILD/'Guide-Comparison.html').write_text(page)
if __name__=='__main__':
 cs=[c for c in CITIES if c in sys.argv[1:]]or list(CITIES)
 build(cs)
