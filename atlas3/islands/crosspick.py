from food import *
from intelligence import *
def cross(c,dist=75):
 dd={d['key']:d for d in load(c)};p,r=coverage(c);vv=list(p)
 pairs=[]
 errors=[]
 for i,k in enumerate(vv):
  d=dd[k];x=p[k]
  if x[-1]!='-':
   m,b=fetch(x[-1]);
   if m.get('code')!=200:errors.append((k,'url',m.get('code')))
  for k2 in vv[i+1:]:
   u=dd[k2];n=near(d,u)
   if n<dist:pairs.append((n,k[:11]+' '+x[3][:23],k2+' '+p[k2][3][:23]))
  for o in d['obs']:
   if (o.get('lat')and near(d,o)>150):errors.append((k,'pin',o['key'],o['name'][:23],near(d,o)))
  if not all(len(t)>1 for t in x[6:8]):errors.append((k,'empty'))
  if re.search(r'[:;]', ''.join(x[3:8])):errors.append((k,'punct'))
 for n,a,b in sorted(pairs):print(n,a,'/',b)
 print('errors',errors)
 print('flags',Counter((x[1],x[2])for x in p.values()))
 print('source coverage',sum(x[-1]!='-'for x in p.values()),'of',len(p))
 if os.getenv('SEED'):
  for i,keys,note in rows(c+'.challenge.tsv'):
   for k in keys.split():
    if k!='-'and k not in dd and k not in unavailable(c):print('challenge',i,k)
 for i,g,u,date,note,keys in rows(c+'.discovery.tsv'):
  m,b=fetch(u);assert m.get('code')==200 and m.get('date')==date,(i,g,u,date)
  for k in keys.split():
   if k!='-'and k not in dd and k not in unavailable(c):print('discovery',g,k)
if __name__=='__main__':cross(sys.argv[1],int(os.getenv('M',80)))
