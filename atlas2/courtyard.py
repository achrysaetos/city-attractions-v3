from v2 import *
from rapidfuzz import process
from pathlib import Path
for block in Path('agents/hksg/challenge.txt').read_text().splitlines():
 c,*items=block.split('|')
 items=list(dict.fromkeys(items))
 official=load(f'agents/hksg/{c}.gov.json');gov={a['key']:a for a in official}
 d=get_sources(c);g,exc,ch=decisions(c)
 rr=choose(c,d);included=visitor(c)
 them={x['key']:x for x in rr};tags={a:norm(label(z['name'])) for a,z in d.items()};own=get_guide(c)
 tags.update({'0'+a:norm(label(k[1]))for a,k in own.items()if a in d})
 tags.update({'1'+a:norm(label(z['native']))for a,z in d.items() if z.get('native')})
 tags.update({'2'+a:norm(label(z['name'])) for a,z in gov.items()})
 def fuzz0(u,v,score_cutoff=0):
  if len(u)>3 and len(v)>3 and (u in v or v in u):
   return max(83+15*min(len(u),len(v))/max(len(u),len(v)),fuzz.ratio(u,v))
  return fuzz.ratio(u,v)
 def best(name):
  seen=set();data=[];first=None
  for match,value,k in process.extract(norm(label(name)),tags,scorer=fuzz0,limit=18):
   if k[0]=='2':
    if not first:first=k[1:]
    continue
   if k[0]in'01':k=k[1:]
   root=g.get(k,k)
   if root in seen:continue
   x=them.get(root) or d[k];used='YES' if root in included else 'cut' if root in them and them[root]['qualified']else 'pts' if root in them else 'out'
   seen.add(root)
   if len(data)<4:data.append((round(value),used,root,x['name'][:25],x['r'],x['v'],round(x.get('score',0),3)))
  return data,first
 out=[]
 for name in items:
  data,first=best(name)
  out.append(dict(search=name,options=data,official=first))
 print(c,len(items),Counter('miss' if x['options'][0][0]<82 else x['options'][0][1]for x in out))
 dump(f'checks/{c}.challenge',out)
 with open(f'checks/{c}.challenge.txt','w')as f:
  for j,x in enumerate(out):
   best=x['options'][0];n='?'if best[0]<82 else best[1]
   print(n,j+1,x['search'],x['official']or'-','|',' | '.join(' '.join(map(str,l))for l in x['options'][:3]),file=f)

