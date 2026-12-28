"""Desk review queues. No automatic merges."""
from v2 import *
from rapidfuzz import process
import itertools
def norms(c,x,guide):
 k=x['key']
 def values():
  yield x['name']
  for p in (x.get('ctname'),x.get('native'),x.get('ename')):
   if p:yield p
  if k in guide:
   yield guide[k][1]
   if guide[k][3]:yield guide[k][3]
 for v in values():
  t=norm(label(v))
  if t:yield t
def dist(a,b):
 if not a.get('lat')or not b.get('lat'):return 100000
 return distance((a['lat'],a['lon']),(b['lat'],b['lon']))
def bundle(row,guide):
 return row['key']+' '+(guide.get(row['key'],[0,''])[1]or row['name'])[:37]+' '+str(row['r'])+'/'+str(row['v'])
def checks(c):
 d=get_sources(c);trace={}
 rr=choose(c,d,trace);pool={x['key']:x for x in rr}
 why=visitor(c);g,ex,ch=decisions(c);guide=get_guide(c)
 seen={};names={};bins=defaultdict(set)
 for k,x in d.items():
  if x.get('closed')or (x.get('off')or 0)>700 or g.get(k,k) in ex:continue
  pins=tuple(set(norms(c,x,guide)))
  seen[k]=pins
  if x['lat']:bins[int(x['lat']*800),int(x['lon']*800)].add(k)
  for i,n in enumerate(pins):names[k+'_'+str(i)]=n
 out=defaultdict(list)
 edges={}
 for x in rr:
  k=x['key']
  if x['qualified'] or x['rankable']and x['score']>=4.25:pass
  else:continue
  citymaj=k in why
  obs=[d[o]for o in x['evidence']]
  # Mismatch within a purported identity
  for a,b in itertools.combinations(obs,2):
   s=dist(a,b)
   score=max((fuzz.ratio(t,u)for t in seen.get(a['key'],[])for u in seen.get(b['key'],[])),default=0)
   if citymaj and (350<s<100000 or score<36 or len(x['pairs'])>1 and abs(a['r']-b['r'])>.83):
    out['paired'].append(str(round(s))+'m '+str(round(score))+' | '+k+' '+bundle(a,{})+' / '+bundle(b,{})+' | '+(a.get('addr')or'')[:40]+' | '+(b.get('addr')or'')[:40])
  # Nearby or alias matches supported by directory, name and/or platform links
  related=set()
  if x['lat']:
   for y0 in range(int(x['lat']*800)-1,int(x['lat']*800)+2):
    for y1 in range(int(x['lon']*800)-1,int(x['lon']*800)+2):
     related.update(bins.get((y0,y1),set()))
  for a in obs:
   if a.get('ta'):related.add('t'+str(a['ta']))
   for t in seen.get(a['key'],[]):
    if len(t)<3:continue
    for _,sim,o in process.extract(t,names,scorer=fuzz.ratio,limit=4,score_cutoff=77):related.add(o.rsplit('_',1)[0])
  for oid in related:
   j=g.get(oid,oid)
   if j==k or j in ex or oid not in seen or ch.get(j,j)==ch.get(k,k):continue
   y=pool.get(j,d[oid]);b=d[oid]
   if y['v']<10 and k not in why:continue
   ids=tuple(sorted((k,j)))
   near=min((dist(a,b)for a in obs),default=100000)
   similar=max((fuzz.ratio(s,t)for a in obs for s in seen.get(a['key'],[])for t in seen.get(oid,[])),default=0)
   linked=any(a.get('ta')and 't'+str(a['ta'])==oid or b.get('ta')and 't'+str(b['ta'])==a['key']for a in obs)
   repeated=k in why and j in why
   if not linked and not(near<140 and similar>=48 or near<700 and similar>=78 or similar>=91 and (near<1900 or similar>98 or near==100000)or repeated and near<50):continue
   hasfamily=family(oid)in [family(a['key'])for a in obs]
   if hasfamily and not (repeated or similar>82 and near<170):continue
   pairs={family(z['key']):z for z in sorted(x['pairs']+(y.get('pairs')or get_pairs([b])),key=lambda z:z['reviews'])}
   f=features(sorted(pairs.values(),key=lambda z:-z['reviews']),c)
   source=sorted([k for k in x['evidence']]+(y.get('evidence')or[oid]))
   if not (x['qualified'] or y.get('qualified') or f['qualified']):continue
   rank=(int(repeated),int(near<250),int(linked),round(similar,2),-round(near))
   changed=x['qualified']!=f['qualified'] and k in why or f['qualified'] and not (x['qualified'] or y.get('qualified'))
   cat='clash'if repeated else'change'if changed else'link'if citymaj or j in why else 'other'
   if ids not in edges or rank>edges[ids][0]:
    desc=('+'if linked else ' ')+'%3d %5dm | '%(int(similar),round(near))+bundle(x,guide)+' / '+bundle(y,guide)+' | '+' '.join(source)+' | '+(x.get('addr')or'')[:29]+' | '+(y.get('addr')or'')[:29]
    edges[ids]=(rank,cat,desc)
 for rank,cat,line in sorted(edges.values(),reverse=True):out[cat].append(line)
 # Unlocated or removed strong observation (excluding out-of-city Taipeis)
 for k,a in sorted(d.items(),key=lambda item:-item[1]['v']):
  if trace.get(k)in pool or trace.get(k)=='outside' or a.get('closed') or a['v']<100 or a['r']<4.3:continue
  if c=='tw'and (not a.get('lat') or a.get('off')):continue
  qual=features(get_pairs([a]),c)
  if qual['qualified']:
   label2='nopin'if trace.get(k)=='unlocated' else'declined'
   out[label2].append(bundle(a,guide)+' | '+str(trace.get(k))+' | '+(a.get('addr') or '')[:34])
 for k in 'change clash link other paired nopin declined'.split():
  Path(f'checks/{c}.check.{k}').write_text('\n'.join(out[k])+('\n'if out[k]else''))
 print(c,len(why),{k:len(v)for k,v in out.items()if v},flush=True)
if __name__=='__main__':
 for c in sys.argv[1:]or CITIES:checks(c)
