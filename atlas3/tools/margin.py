"""Re-read a symmetric sample of Google directory decisions close to the rule, independent of editorial order."""
from reliability import *
from qc import ROOT,rx,save
def queue(c,candidates=None):
 data=rx('candidate/'+c+'.json')if (ROOT/f'candidate/{c}.json').is_file()else rx('pool/'+c+'.json')
 picks=[]
 for x in data:
  if x['state']not in ('Review','Below') or x['v']<80:continue
  for o in x['obs']:
   if o['key'][0] not in 'dw' or not individual(o):continue
   status=x['state']=='Review'
   r=recheck(c,x,o,1 if not status else -1,False)
   n=recheck(c,x,o,1 if not status else -1,True)
   if status and r and n or not status and not r and not n:continue
   picks.append((status,x['g'],x['key'],x['name'],o['key'],o['r'],o['v'],o['url'],'stars'if status!=r else 'count'))
 # Selected locations are included in the comprehensive directory tests regardless of threshold proximity.
 from qc import Q
 selected=set(Q(c).notes) if (ROOT/f'blind/{c}').is_dir()else set()
 domains=defaultdict(list)
 for row in picks:
  if row[4][0]=='w' and row[2]not in selected:domains[row[:2]].append(row)
 out=[]
 for key,rows in sorted(domains.items()):
  seq=sorted(rows,key=lambda r:(-r[6],r[2]))
  if key[1] in 'SF' and len(seq)>24:
   rest=seq[12:]
   seq=seq[:12]+[rest[round(i*(len(rest)-1)/11)]for i in range(12)]
  out.extend(seq)
 return out
def recheck(c,x,o,sign,vol):
 fact=dict(o)
 if vol:fact.update(v=max(1,round(o['v']*(1.1 if sign>0 else .9))))
 else:fact.update(r=min(5,max(1,round(o['r']+sign*.1,2))))
 return bool(evaluate(c,x['g'],[fact if a==o else a for a in x['obs']])['band'])
def run(cs,fetch=False):
 client=Client(9.1)
 for c in cs:
  choices=queue(c)
  todo=[a for a in choices if not Path(f'raw/verify/{c}-{a[4]}-check.json').exists()]
  print(c,'eligible',len(choices),'pending',len(todo),dict(Counter(f'{int(l[0])}{l[1]}'for l in todo)),flush=True)
  if fetch:
   dest='checks/'+c+'.margin.tsv'
   if not (ROOT/dest).is_file():save(dest,choices)
   else:
    from qc import rows
    todo=[a for a in rows(dest) if not Path(f'raw/verify/{c}-{a[4]}-check.json').exists()]
   if not (ROOT/'blind'/c).is_dir():raise ValueError('Initial decisions required')
   for i,(state,g,k,n,j,r,v,url,kind)in enumerate(todo):
    if len(client.blocks)>=2:break
    path=root/f'raw/verify/{c}-{j}-check.json'
    if path.exists():continue
    data=client.get(url,path,inspect)
    card=data.get('card',{})
    print(c,i+1,len(todo),k,j,v,r,card.get('numRatings',card.get('v')),card.get('rating',card.get('r')),data.get('flags'),flush=True)
if __name__=='__main__':run([s for s in sys.argv[1:]if not s.startswith('--')]or names,'--fetch'in sys.argv)
