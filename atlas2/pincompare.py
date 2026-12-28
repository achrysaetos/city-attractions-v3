from v2 import *
def near(c):
 d=get_sources(c);rr=choose(c,d);g,ex,chain=decisions(c);why=visitor(c)
 true={a['key']for a in rr if a['key']in why}
 names=get_guide(c)
 cand=[d[o] for x in rr for o in x['evidence']if d[o].get('lat')]
 out=[]
 for x in rr:
  if x['key']not in true:continue
  families={family(r)for r in x['evidence']};k=x['key']
  for y in cand:
   if family(y['key'])in families:continue
   old=g.get(y['key'],y['key'])
   if old==k or old in ex or chain.get(k,k)==chain.get(old,old):continue
   def distance2(r):return ((r['lat']-y['lat'])*111196)**2+((r['lon']-y['lon'])*111196*math.cos(math.radians(r['lat'])))**2
   minimum=math.sqrt(min(distance2(r)for r in [x]+[d[o]for o in x['evidence']if d[o].get('lat')]))
   if minimum>21:continue
   out.append((round(minimum),k+' '+names[k][1][:32]+' — '+y['key']+' '+y['name'][:32]+' '+(y.get('native')or'')[:17]+' '+str(y['r'])+'/'+str(y['v'])+' @'+old))
 Path('checks/'+c+'.pins').write_text('\n'.join(str(m)+' '+l for m,l in sorted(out)))
 print(c,len(out),flush=True)
for a in sys.argv[1:]or CITIES:near(a)
