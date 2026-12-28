from unify import *
RULES={c:(4.4,50) for c in CITIES}
K=.20
def qualifies(x,city):
 return (x['r']>=4.3 and x['v']>=300) or (x['r']>=4.4 and x['v']>=RULES[city][1])
def manual(city,ext):
 p=Path('edits/'+city+'.'+ext)
 return [s.strip() for s in p.read_text().splitlines() if s.strip() and not s.strip().startswith('#')] if p.exists() else []
def decisions(city):
 group={}
 for l in manual(city,'merge'):
  ids=l.split('|')[0].split()
  old={group[k] for k in ids if k in group}
  for oldkey in old:
   ids.extend([k for k,v in group.items() if v==oldkey and k not in ids])
  for k in ids:group[k]=ids[0]
 exclude={k:l.split('|')[-1] for l in manual(city,'exclude') for k in l.split('|')[0].split()}
 chains={}
 for l in manual(city,'chains'):
  ids=[group.get(k,k) for k in l.split('|')[0].split()]
  related={chains[k] for k in ids if k in chains}
  for k in list(chains):
   if chains[k] in related:chains[k]=ids[0]
  for k in ids:chains[k]=ids[0]
 return group,exclude,chains
def get_score(x,k=K):return score(x['r'],x['v'],k=k)
def rated(g,k=K):
 return sorted(g,key=lambda x:(-get_score(x,k),-x['v'],-x['r'],x['name'].casefold(),x['key']))
def candidates(city,d,cut=None,no_loc=False):
 group,exclude,chains=decisions(city)
 sets=defaultdict(list)
 anchors={k:line.split()[0] for line in manual(city,'anchor') for k in line.split()[1:]}
 rfloor,vfloor=cut or RULES[city]
 def ok(o):return o['r']>=rfloor and o['v']>=vfloor if cut else qualifies(o,city)
 for x in d.values():
  k=x['key']
  if x.get('closed'):continue
  if (x.get('off') or 0)>700:continue
  if x['v']<vfloor and k not in group:continue
  sets[group.get(k,k)].append(x)
 pins={s.split('|')[0]:s.split('|')[1:] for s in manual(city,'pin')}
 addresses={s.split('|')[0]:s.split('|')[1] for s in manual(city,'address')}
 wards={s.split()[0]:s.split(' ',1)[1] for s in manual(city,'ward')}
 out=[]
 for root,obs in sets.items():
  if root in exclude:continue
  obs=sorted(obs,key=lambda x:(int(not ok(x)),-x['v'],0 if x['key'][0]=='c' else 1,x['key']))
  x=obs[0].copy()
  if not ok(x):continue
  x['base']=round(get_score(x),6)
  x['primary']=x['key'];x['key']=root
  x['evidence']=[o['key'] for o in obs]
  if len(obs)>1:
   loc=next((o for o in sorted(obs,key=lambda a:('cwdtz' if city in CN else 'wdctz').find(a['key'][0])) if o.get('lat')),x)
   for j in ('area','lat','lon','off'):x[j]=loc[j]
   if loc.get('addr'):x['addr']=loc['addr']
   for j in ('native','placeid','price','foods','website'):
    if not x.get(j):x[j]=next((o[j] for o in obs if o.get(j)),None)
  if root in anchors:
   pin=d.get(anchors[root])
   if pin and pin.get('lat'):
    x['lat']=pin['lat'];x['lon']=pin['lon'];x['area']=pin['area'];x['pinref']=pin['url'];x['off']=pin['off']
  if root in pins:
   lat,lon,*refs=pins[root];lat=float(lat);lon=float(lon)
   x['lat']=lat;x['lon']=lon;x['area'],x['off']=which_area(city,lat,lon)
   x['pinref']=refs[0];x['pin_note']=refs[1] if len(refs)>1 else ''
  if root in addresses:
   x['addr']=addresses[root]
   x['placeid']=None
  if root in wards:
   assert wards[root] in x['addr'] and x.get('lat')
   x['area']=wards[root]
  if x.get('lat') or no_loc:out.append(x)
 kept=[]
 used=set()
 for x in rated(out):
  k=chains.get(x['key'],x['key'])
  if k in used:continue
  used.add(k)
  kept.append(x)
 return kept
def check(city,d,n=300,no_loc=False,cut=None):
 rr=candidates(city,d,cut=cut,no_loc=no_loc)
 print('Sufficient:',len(rr),'before combining',sum(qualifies(a,city) and not a.get('closed') for a in d.values()))
 print('Scores:',[(i+1,round(x['base'],3),x.get('native') or x['name']) for i,x in enumerate(rr[:n]) if i in [0,1,2,3,4,24,49,99,199,249,n-1]])
 print('Sources',Counter(x['source'] for x in rr[:n]),'geolocated',sum(bool(x.get('lat')) for x in rr[:n]),'min',min(x['r'] for x in rr[:n]),min(x['v'] for x in rr[:n]))
 print('Robustness:',[(f,len({a['key'] for a in rated(rr,f)[:n]}&{a['key'] for a in rr[:n]})) for f in [.10,.15,.25,.30]])
 return rr
if __name__=='__main__':
 for city in sys.argv[1:]:
  d=all_rows(city)
  check(city,d,no_loc=True)
