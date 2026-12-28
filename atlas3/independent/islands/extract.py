from small import *
def lines(c,props,n=390,v='body',context=0,N=0):
 urls={**{str(i):r[-1]for i,r in enumerate(fr(c)[1:],1)},**refs(c)}
 for key,rex in props.items():
  k=str(key);u=urls.get(k,k)
  if not u.startswith('http')or not fn(u).exists():print(k,'Missing');continue
  d=json.loads(fn(u).read_text())
  if d.get('code')!=200:print(k,d.get('code'));continue
  l=d.get(v,[])
  if type(l)==str:l=l.splitlines()
  else:l=[str(r)if type(r)!=list else ' '.join(r)for r in l]
  ind=[i for i,line in enumerate(l)if re.search(rex,line,re.I)]
  out=' / '.join(dict.fromkeys(l[j] for i in ind for j in range(max(0,i-context),min(len(l),i+context+1))))
  print(k,out[N:N+n]if out else d.get('title','')[:60]+' : '+str(len(l))+' lines')
if __name__=='__main__':exec(sys.argv[1])
