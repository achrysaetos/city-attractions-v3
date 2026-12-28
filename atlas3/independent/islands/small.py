from check import *
def fr(c):return [None]+json.loads(Path(c+'.freeze.json').read_text())
def seq(s):
 for token in s.split():
  if '-'in token:
   a,b=map(int,token.split('-'));yield from range(a,b+1)
  else:yield int(token)
def read(c,ids='',what='r',size=1):
 choices=fr(c)
 q=Q(c)if set(what).intersection('og')else None
 for i in (seq(ids) if ids else range(1,len(choices))):
  k,g,grade,name,native,tag,why,tip,url=choices[i]
  if q:a=q.d[k]
  print(i,name,(native if 'n' in what else ''),(grade+' '+tag if 't' in what else ''),(str(round(a['q'],2))+' '+' '.join(f'{o["r"]}/{o["v"]}'for o in a['obs']) if 'g' in what else ''))
  if 'r' in what:print(why,tip)
  if 'u' in what:print(url)
  if 'o' in what:
   for o in a['obs']:print('   ',o['name'][:65],str(o.get('addr',''))[:88],str(o.get('website',''))[:52],o.get('status','-'))
   if a['pinnote']:print('   ',a['pinnote'])
def refs(c):
 f0=Path(c+'.refs');return {x[0]:x[1]for x in tsv(f0)}if f0.exists()else{}
def page(c,s,mode='body',rx='',size=700,context=0):
 urls={**{str(i):r[-1]for i,r in enumerate(fr(c)[1:],1)},**refs(c)}
 for k in s.split():
  u=urls.get(k,k)
  if u=='-'or not fn(u).exists():print(k,'-',u);continue
  print(k,end=' ');show(u,mode=mode,rx=rx,size=size,context=context)
def inspect(c,s,obs=2):
 q=Q(c)
 for k in s.split():
  a=q.d[k]; print(k,a['name'],a['g'],a['r'],a['v'],a['allowed'],a['band'],round(a['q'],3),a['area'],a['lat'],a['lon'])
  for o in a['obs']:
   if obs:print(' ',o['key'],o['name'],o['r'],o['v'],str(o.get('addr',''))[:85],str(o.get('website',''))if obs==2 else'')
def target(c,s,extra=''):
 urls={**{str(i):r[-1]for i,r in enumerate(fr(c)[1:],1)},**refs(c)}
 print(json.dumps([urls.get(k,k)for k in s.split()+extra.split()if urls.get(k,k)!='-' and not fn(urls.get(k,k)).exists()]))
if __name__=='__main__':exec(sys.argv[1])
