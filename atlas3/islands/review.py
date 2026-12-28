from places import *
from public import fetch,tree,textbody
from intelligence import docmap
def coverage(c):
 picks={r[0]:r for r in rows(c+'.picks.tsv')}
 rejects={k:r for r in rows(c+'.reject.tsv') for k in r[0].split()}
 return picks,rejects
def display(c,cat='ASFER',state='Review',exclude=True,pattern='',detail=0,order='area',start=0,end=99999):
 dd=load(c);picks,rejects=coverage(c);reviewed=set(picks)|set(rejects)
 match=lambda d:re.search(pattern,' '.join(d['alt']+d['tags']+[d['key'],d['area']]),re.I)
 rr=[p for p in dd if p['g'] in cat and (state=='*' or p['state'] in state.split(',')) and (not exclude or p['key'] not in reviewed) and (not pattern or match(p))]
 crit={'area':lambda d:(d['g'],d['area'],-d['v']), 'v':lambda d:(d['g'],-d['v']), 'name':lambda d:(d['g'],d['name'].lower()), 'tag':lambda d:(d['g'],d['tags'][0].lower() if d['tags'] else 'zzz',-d['v'])}
 rr=sorted(rr,key=crit[order])
 for i,d in list(enumerate(rr,1))[start:end]:
  k=d['key'];labels=d['tags'];n=qnames(d)
  out=[k,d['g'],d['area'][:5] or '#',str(d['r']),str(d['v']),d['band'][:1] or (d['allowed']+'-'),n[:74]]
  if detail:out.append(','.join(labels[:2])[:40])
  if detail>1:out.append(d['addr'][:110]);out.append(d['web'][:90])
  if detail>2:out.append(str([(o['key'],o['name'][:22],o['r'],o['v'])for o in d['obs']]))
  print(' '.join(out))
 print(len(rr),'records')
def append(c,part):
 data={d['key']:d for d in load(c)};picks,rejects=coverage(c);records=rows(c+'.'+part+'.tsv')
 refs=docmap(c)
 for ln in sys.stdin:
  if ln.startswith('#') or not ln.strip():continue
  r=ln.strip().split('|');ks=r[0].split()
  for k in ks:
   assert k in data,(k,r)
   if part in ('picks','reject'):
    assert k not in picks and k not in rejects,k
    assert data[k]['state']=='Review',str((k,data[k]['state'],data[k]['g']))
  if part=='picks':
   assert len(r)==9 and len(ks)==1 and r[2] in ('22','21','12') and r[1] in 'ASFRE',r
   assert data[k]['g']==r[1],(k,r[1],data[k]['g'])
   assert all(x.strip()==x and x for x in r),r
   assert not any(t in r[j] for t in (':',';')for j in range(3,8)),r
   assert r[6][-1] in '.!?' and r[7][-1] in '.!?',r
   if r[-1]!='-':
    u=refs.get(r[-1],r[-1]);m,_=fetch(u)
    assert m.get('code')==200 and u.startswith('https://'),(r[-1],u)
    r[-1]=u
   picks[k]=r
  if part=='reject':
   assert len(r)==2 and not any(t in r[1] for t in (':',';')) and r[1].endswith('.'),r
   for k in ks:rejects[k]=r
  records.append(r)
 savetab(c+'.'+part+'.tsv',records)
 print(c,part,len(records),len(picks),len(rejects))
def check(c):
 dd={d['key']:d for d in load(c)};p,r=coverage(c)
 print(c,'picks',Counter(o[1] for o in p.values()),'rejects',len(r))
 print('remaining',Counter(d['g'] for k,d in dd.items() if d['state']=='Review' and k not in p and k not in r))
 print('invalid picks',[(k,o[3],dd.get(k,{}).get('state'),dd.get(k,{}).get('g'))for k,o in p.items() if k not in dd or dd[k]['state']!='Review' or dd[k]['g']!=o[1]])
 print('invalid rejects',[k for k in r if k in p or k not in dd or dd[k]['state']!='Review'])
 print('invalid challenges',[(row[0],k) for row in rows(c+'.challenge.tsv') for k in row[1].split()if k!='-' and k not in dd and k not in unavailable(c)])
def docs(c,*keys):
 dd={d['key']:d for d in load(c)}
 for k in keys:
  d=dd[k]
  print(k,qnames(d),d['r'],d['v'],d['state'],d['g'],d['area'],d['lat'],d['lon'],d['addr'][:105],d['web'])
  print(d['tags'][:6],[(o['key'],o['r'],o['v'],o['name'][:42])for o in d['obs']])
if __name__=='__main__':
 op,c,*args=sys.argv[1:]
 if op=='d':display(c,*args if args else ['ASFER'],exclude=not os.getenv('ALL'),pattern=os.getenv('PAT',''),detail=int(os.getenv('DETAIL',0)),order=os.getenv('ORDER','area'),start=int(os.getenv('START',0)),end=int(os.getenv('END',99999)))
 elif op=='v':docs(c,*args)
 elif op=='check':check(c)
 else:append(c,op)
