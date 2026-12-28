from v2 import *
from rapidfuzz import process
for c in ('hk','sg'):
 seq={a.strip().split()[2]:a.strip().split()[1]for a in open('logs/cthk2') if a.strip().split()[0].isnumeric()and a.strip().split()[1]==c}
 d=get_sources(c);g,e,ch=decisions(c)
 new=[x for k,x in d.items()if k[1:]in seq and k.startswith('c') and k not in g]
 out=[z for z in d.values()if z['key'][0]in'dwt' and z.get('lat')and not z.get('closed')]
 names={z['key']:norm(label(z['name']))for z in out}
 lines=[]
 for x in sorted(new,key=lambda x:-x['v']):
  if not x.get('lat'):continue
  hits=sorted([(distance((q['lat'],q['lon']),(x['lat'],x['lon'])),q['key'],q['name'])for q in out])
  near=[f'{k} {n[:20]} {round(ds)}m' for ds,k,n in hits[:4]if ds<60]
  high=[]
  for s,sim,k in process.extract(norm(label(x['name'])),names,scorer=fuzz.ratio,limit=4):
   q=d[k]
   dist=distance((q['lat'],q['lon']),(x['lat'],x['lon']))
   if sim>=72 and (dist<1500 or sim>95)and dist>60:high.append(k+' '+q['name'][:24]+' '+str(round(dist))+'m')
  lines.append(' '.join([x['key'],x.get('ctname') or'',x['name'][:23]])+' | '+','.join(near)+' | '+','.join(high))
 Path('checks/'+c+'.ctedge').write_text('\n'.join(lines)+'\n')
