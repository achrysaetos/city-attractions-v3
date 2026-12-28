from study import *
from visit import *
def choices(c):
 q=Q(c);return [None]+list(q.notes.values()),q
def sources(c,ids,mode='body',rx='',size=2200,context=0):
 rows,q=choices(c)
 for id in map(int,ids.split()):
  k,cat,g,n,_,_,_,_,u=rows[id]
  print(id,k,n)
  if u=='-' or not fn(u).exists():print('NO PAGE',u);continue
  show(u,mode,rx,size,context)
def urls(c,ids):
 rows,q=choices(c)
 print(json.dumps([rows[i][-1] for i in map(int,ids.split()) if rows[i][-1]!='-' and not fn(rows[i][-1]).exists()]))
def anomalies(c):
 rows,q=choices(c)
 for i,r in enumerate(rows[1:],1):
  a=q.d[r[0]]
  for o in a['obs']:
   if o.get('lat') and o.get('lon'):
    d=loc([o['lat'],o['lon']],[a['lat'],a['lon']])
    if d>300:print(i,a['key'],r[3],o['key'],o['name'],d,'m',a['pinnote'][:43])
def point(c,ids):
 rows,q=choices(c)
 q.pr([rows[i][0] for i in map(int,ids.split())])
if __name__=='__main__':exec(sys.argv[1])
