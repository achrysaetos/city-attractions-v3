from assist import *
import sys
for c in sys.argv[1:] or CITIES:
 d=all_rows(c)
 t=candidates(c,d)
 bad=[];needs=[]
 ks={x['key']for x in load('data/'+c+'_final.json')}
 used={v['key']for w in [.10,.15,.25,.30]for v in rated(t,w)[:300]}
 for i,x in enumerate(t,1):
  if x['key']in ks:continue
  typ=primary(x)
  if re.search(ruleal,typ,re.I):bad.append((i,x['key'],x['name'][:30],typ,x['key']in used))
  if x['key'] in used:
   needs.append((i,x['key'],(x.get('native')or x['name'])[:37],typ))
 print(c,'unranked accommodation/service labels',len(bad),'in stress',sum(q[-1]for q in bad),'sensitivity set',len(needs),flush=True)
 for u,items in [('excludecheck',bad),('alternative',needs)]:
  Path(f'logs/{c}.{u}').write_text(''.join(' '.join(str(z) for z in row)+'\n'for row in items))

