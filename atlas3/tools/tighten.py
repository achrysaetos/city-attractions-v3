"""Complete the near-count check on public, exact, individual listings.
Choose either side of the actual gate using a 2% change only. Use the same
source and definition each time. Save all checks, regardless of direction.
"""
from margin import *
import math
def over(c,x,o):
 before=bool(x['band'])
 n=o['v']
 a=math.ceil((.98 if before else 1.02)*n-1e-9) if before else math.floor(n*1.02+1e-8)
 v=[dict(t,v=a)if t['key']==o['key']else t for t in x['obs']]
 return before!=bool(evaluate(c,x['g'],v)['band'])
def pick(c):
 data=rx('candidate/'+c+'.json')
 out=[]
 for x in data:
  if x['state'] not in ('Review','Below') or x['v']<95:continue
  for o in x['obs']:
   if o['key'][0]in'dw' and individual(o) and over(c,x,o):
    out.append((bool(x['band']),x['g'],x['key'],x['name'],o['key'],o['r'],o['v'],o['url'],'count'))
 return out
def work(cs,fetch=False):
 client=Client(10.2)
 bad={x[-1]for x in tsv(root/'log/unavailable.tsv')}
 for c in cs:
  eligible=pick(c)
  dest='checks/'+c+'.close.tsv'
  if fetch:
   if not (ROOT/dest).is_file():save(dest,eligible)
   else:eligible=tsv(ROOT/dest)
  todo=[x for x in eligible if not Path(f'raw/verify/{c}-{x[4]}-check.json').exists() and x[7] not in bad]
  print(c,len(eligible),len(todo),', '.join(f'{x[4]} {x[3][:18]} {x[6]}'for x in todo[:20]),flush=True)
  if fetch:
   for row in todo:
    j=row[4];url=row[7]
    if client.blocks:break
    path=root/f'raw/verify/{c}-{j}-check.json'
    data=client.get(url,path,inspect)
    card=data.get('card',{})
    print(c,j,*row[5:7],card.get('numRatings',card.get('v')),card.get('rating',card.get('r')),data.get('flags'),flush=True)
if __name__=='__main__':work([s for s in sys.argv[1:]if not s.startswith('--')]or names,'--fetch'in sys.argv)
