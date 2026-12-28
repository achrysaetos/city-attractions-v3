from decide import *
def match(c,word):
 return [x for x in names(c,'F') if re.search(word,x['native']+' / '+x['name'],re.I)]
def show(x,mode=0):
 out=x['key']+' '+(x['native'] or x['name']).replace('\u200b','')+f" {x['r']}·{x['v']}"
 if mode>0: out+=' '+'/'.join(next((o.get('foods',[])for o in x['obs'] if o.get('foods')),[])[:3])
 if mode>1: out+=' '+x['addr'][:37]
 print(out)
def reject(c,src,test=True):
 raws=[]
 for ln in src.splitlines():
  if not ln or ln.startswith('#'):continue
  p,s=ln.split('|')
  xs=match(c,p)
  ks=' '.join(x['key'] for x in xs)
  if test:print(p,len(xs),','.join((x['native'] or x['name']).split('(')[0][:24] for x in xs[:6]))
  if xs:raws.append(ks+'|'+s)
 if not test and raws:writedecisions(c,'\n'.join(raws))
if __name__=='__main__':
 c=sys.argv[1]
 p=sys.argv[2] if len(sys.argv)>2 else '.'
 if p in ['test','reject']:reject(c,sys.stdin.read(),p=='test')
 elif p=='stats':
  a=collections.Counter(re.split('[（(·]',x['native'] or x['name'])[0] for x in names(c,'F'))
  print(' '.join(n+'·'+str(j) for n,j in a.most_common() if j>=2))
 else:
  m=int(sys.argv[3])if len(sys.argv)>3 else 0
  for x in match(c,p):show(x,m)
