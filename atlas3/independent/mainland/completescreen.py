from selected import *
def screened(c):
 d,k,id,dis,f,r,e,l=stage(c)
 moved={o for o,new in e.get('rename',[])if o==new}
 join={x[0]:x[1:] for x in e.get('join',[])}
 a=[];notes={}
 for line in (home/f'{c}.notes').read_text().splitlines():
  n,reason=line.split(' ',1);z=d[int(n)]['key'] if n.isdigit()else n
  assert z not in notes,z
  notes[z]=reason
 additions={'c94560231':'A','c10561566':'F'}if c=='sz' else {}
 extras=0
 for z in dict.fromkeys(list(l)+list(f)+list(additions)):
  if z not in notes:print('New',c,z,l[z][3]);continue
  selected='live'if z in l else ('withdrawn' if z in f else 'suggested')
  cat=(l.get(z)or f.get(z)or [None,additions.get(z)])[1]
  if z in k:
   pools=defaultdict(list)
   for alias in [z]+join.get(z,[]):
    for o in k[alias]['obs']:
     if o['key'] in moved and o['key']!=alias:continue
     pools[o['platform']].append(o)
   obs=[rule.primary(t) for t in pools.values()]
   source='frozen observations'
  else:
   match=[m for line in e['discovery']if z in line[-1].split() and (m:=re.search(r'([1-5]\.\d) from ([\d,]+)',line[4]))][0]
   obs=[{'r':float(match[1]),'v':int(match[2].replace(',','')),'platform':z[0],'key':z}]
   source='staging discovery only';extras+=1
  q=rule.evaluate(c,cat,obs)
  if not q['band']:print('FAIL',z,q['reason'])
  state='support'
  if z in {'c20464099','c11098720'} or selected=='withdrawn':state='omit'
  if z in {'t2011113'}:state='query'
  if z in additions:state='consider'
  a.append([c,z,cat,selected,state,source,q['band']or'-',str(q['r']),q['n'],f"{q['q']:.5f}",notes[z]])
 print(c,len(l),len(a),'additional source cards',extras,'new/old',set(notes)-{x[1] for x in a})
 return a
if __name__=='__main__':
 rows=sum((screened(c)for c in 'sh sz bj'.split()),[])
 print(len(rows),Counter((a[3],a[4])for a in rows))
 output(home/'screened.tsv',rows)
