from comparison import *
units=read('work/units.json')
proposals=read('work/pairs.json')
bridges=read('work/bridge.json')
un={m:k for k,arr in units.items()for m in arr}
assoc=defaultdict(set)
for ks in bridges.values():
 if len(ks)>14: continue
 for k in ks:assoc[k].update(set(ks)-{k})
def mstr(u):return byid[units[u][0]]['searchName']
def af(u):return {guides[byid[m]['guide']]['family']for m in units[u]if byid[m]['guide']in direct}
def uf(u):return {byid[m]['guide']for m in units[u]}
def detail(u):return byid[units[u][0]]['detail']
def unum(k,t):return k if k[0]in 'ASFRE'else t+k
def seq(s,t=''):
 if type(s)!=str:return s
 result=[]
 for z in re.split('[, ]+',s):
  if not z:continue
  if z[0]in 'ASFRE':t=z[0]
  if z.startswith('G'):result.append(un[long(z)]);continue
  a,_,b=z.lstrip('ASFRE').partition('-')
  result.extend(t+str(j)for j in range(int(a),int(b or a)+1))
 return result
def explain(s,t='',n=3,lim=35,addr=22,related=4,refs=False,low=77,verbose=False):
 for k in seq(s,t):
  if k not in units:print('?',k);continue
  details=detail(k)
  cx=[z[-1]for z in proposals[k]if z[0]>=low][:n]
  hits=assoc[k];b=','.join(z for z in sorted(hits,key=lambda v:(-len(af(v)),v[0],int(v[1:])))[:related])
  nm=(k+'·'+str(len(af(k)))if len(af(k))>1 else k if af(k)else k+'^')+' '+mstr(k)[:lim]
  if details and addr:nm+='@'+details[:addr]
  if b:nm+='~'+b
  if refs:nm+=' '+','.join(short(i)for i in units[k])
  print(nm+(' = '+' / '.join(('*'if q in picked else '+'if pool[q]['band']else'')+(q+' ' if verbose else '')+names[q][:28]+(' @'+pool[q]['addr'][:15]if verbose else'')for q in cx)if cx else ''))
def hints(q,t='',**kw):explain([u for u in units if (not t or u[0]in t)and re.search(q,mstr(u)+' '+detail(u),re.I)],**kw)
def many(q,t='',n=1):
 for u in seq(q,t):
  print(u,mstr(u),detail(u),*[short(x)for x in units[u]])
  for a,b,c,k in proposals[u][:n]:print(' ',a,b,c,summary(k,True))
def allfor(k,s=82):
 explain([u for u,v in proposals.items()if any(x[-1]in k.split()and x[0]>=s for x in v)],refs=True)
def byarticle(q):
 for i in str(q).split():
  k=long(i)
  print(k,guides[k]['title'])
  print(' | '.join(un[n]+' '+m['searchName']+' '+m['detail'][:22]for n,m in byid.items()if m['guide']==k))
def lkp(s,n=1,t=''):
 for k in seq(s,t):
  print(k,' '.join(id[-1]+' '+names[id[-1]][:24] for id in proposals[k][:n]))
def flagmap():
 for m in flags:
  h=[un[q]for q in byid if byid[q]['guide']==m['guide']and (norm(m['name'])in norm(byid[q]['searchName'])or norm(byid[q]['searchName'])in norm(m['name']))]
  print(m['guide'],m['name'],m['flag'],' '.join(h))

