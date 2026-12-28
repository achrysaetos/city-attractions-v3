from crosscheck import *
from itertools import combinations
def audit(c):
 d=get_sources(c);g,ex,ch=decisions(c)
 rr=choose(c,d);pool={x['key']:x for x in rr};parents={j:x['key']for x in rr for j in x['evidence']}
 t_dir={k:x for k,x in d.items() if k in parents}
 guide=get_guide(c);keys={k:list(set(norms(c,x,guide)))for k,x in t_dir.items()}
 bins=defaultdict(list)
 for k,x in t_dir.items():
  if not x.get('lat'):continue
  bins[int(x['lat']*410),int(x['lon']*410)].append(k)
 index={}
 for k,x in t_dir.items():
  if not x.get('lat'):continue
  h,w=int(x['lat']*410),int(x['lon']*410)
  for i in range(-1,2):
   for j in range(-1,2):
    for t in bins[h+i,w+j]:
     if k>=t or parents[k]==parents[t] or not keys[k]or not keys[t]:continue
     a,b=parents[k],parents[t]
     if ch.get(a,a)==ch.get(b,b):continue
     y=d[t]
     ne=dist(x,y);sim=max(fuzz.ratio(q,u)for q in keys[k]for u in keys[t])
     if family(k)==family(t):
      if not (sim>96 and ne<55):continue
     if ne>265 or (sim<84 and not (ne<=48 and sim>=71 or ne<12 and sim>=58)):continue
     e=tuple(sorted([a,b]));left,right=pool[a],pool[b]
     if left['qualified']or right['qualified']or left['v']>=right['v']and a in guide:
      pass
     combined={family(z['key']):z for z in sorted(left['pairs']+right['pairs'],key=lambda z:z['reviews'])}
     fx=features(sorted(combined.values(),key=lambda u:-u['reviews']),c)
     active='!'if left['qualified']or right['qualified']or fx['qualified']else' '
     risk='X'if any(family(q)==family(v)for q in left['evidence']for v in right['evidence'])else' '
     quality=round(sim-abs(ne)**.6*.9,2)
     desc=f"{active}{risk} {round(sim):>3} {round(ne):>3} {a} {b}|{x['name'][:34]} / {y['name'][:31]}|{(x.get('addr')or'')[:45]} / {(y.get('addr')or'')[:42]}"
     if e in index and quality<index[e][0]:continue
     index[e]=quality,active=='!',risk,desc
 seq=[v[3]for v in sorted(index.values(),key=lambda v:(not v[1],v[2],-v[0],v[3]))]
 print(c,len(seq),'active',sum(r.startswith('!')for r in seq),'no conflicts',sum(v[1]!='X'for v in seq),flush=True)
 Path('checks/'+c+'.dcmp').write_text('\n'.join(str(i+1)+' '+row for i,row in enumerate(seq))+'\n')
if __name__=='__main__':
 for c in sys.argv[1:]or('hk','sg'):audit(c)

