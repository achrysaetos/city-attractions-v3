from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.rule import *
from tools.screen import distance
from rapidfuzz import fuzz
def delta(c):
 new=read(root/f'checks/{c}.add.json')
 known={t['key']for t in read(root/f'new/{c}.add.json')}|{r[0] for r in tsv(root/f'checks/{c}.skip.tsv')}
 seen=read(root/f'checks/preview/{c}.json')
 alt0=[]
 for z in seen:
  seg=[norm(t)for t in z['alt']if norm(t)];alt0.append((seg,z))
 for x in new:
  if x['key']in known:continue
  matches=[]
  n=norm(x['name'])
  for aa,z in alt0:
   if x['key']==z['key']:continue
   dd=round(distance((x['lat'],x['lon']),(z['lat'],z['lon']))) if z['lat']else -1
   if dd>450 and n not in aa:continue
   rt=round(max(fuzz.ratio(v,n)for v in aa))
   if dd>=0 and dd<14 or rt>=83 or rt>=52 and dd>=0 and dd<55:
    matches.append((rt+max(0,18-dd/2),z['key']+' '+z['name'][:22]+' '+str(dd)+'m'))
  line=f"{x['key']} {x['r']}/{x['v']} {x['name'][:44]} {','.join(x['cat'][:1])[:15]}"+(' closed'if x['closed']else'')
  if matches:line+=' → '+' | '.join(m[1] for m in sorted(matches,reverse=True)[:3])
  print(line)
if __name__=='__main__':
 for c in sys.argv[1:]or names:
  print(c)
  delta(c)
