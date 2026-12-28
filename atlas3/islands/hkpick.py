from intelligence import *
from review import coverage
from places import qnames,fuzz
def norm(n):
 return re.sub('[^a-z0-9]','',re.sub(r'\b(the|and|Hong Kong|HK|North|South|East|West)\b','',n,flags=re.I).strip().lower())
def mapguide(ty='ASRE',state='Review',f=''):
 dd=load('hk');p,r=coverage('hk');guides=rows('hk.guides.tsv');D={k:n for k,n,a,v in guides};norms={k:norm(n)for k,n in D.items()}
 out=[];other=[]
 for d in sorted(dd,key=lambda d:(d['g'],d['area'],-d['v'])):
  k=d['key']
  if d['g']not in ty or d['state']!=state or k in p or k in r:continue
  names=set(t for n in d['alt'] if len(t:=norm(n))>=5)
  if not names:other.append([k,d['name'][:22]]);continue
  scores=sorted(((max(fuzz.ratio(n,a)for a in names),k2)for k2,n in norms.items()),reverse=True)
  hit=[]
  for score,g in scores:
   if score<76:break
   if any(k2[0]==g[0] for sc,k2 in hit):continue
   hit.append((score,g))
  if not hit:other.append([k,d['name'][:22]]);continue
  out.append([k,d['name'][:23],*(g for score,g in hit)])
 if f:savetab(f,out);savetab(f+'.left',other)
 print('total',len(out),'unmatched',len(other))
 if os.getenv('MISSES'):
  print(' '.join(n for k,n in other))
 if os.getenv('LOW'):
  print(' | '.join(k+' '+n[:15]+' '+g+' '+D[g][:20] for k,n,*gs in out for g in gs if norm(n)!=norm(D[g])))
def guide(k):
 d=docmap('hk');u=d[k];m,b=fetch(u)
 if m.get('code')!=200:return '(Unavailable '+str(m.get('code'))+')'
 s=textbody(tree(b))
 if k[0]=='G':s=s.split('District Spots ')[-1]
 if k[0]=='H' and k[1:].isnumeric():
  s=s[1860:]
  if 'More details' in s:s=s.split('More details')[0]
 return s
if __name__=='__main__':
 op,*a=sys.argv[1:]
 if op=='map':mapguide(*a)
 if op=='show':
  D=docmap('hk')
  for k in a:print(k,guide(k)[int(os.environ.get('O',0)):int(os.environ.get('L',420))])
 if op=='ask':
  ll=[k for r in rows(a[0])for k in r[2:]if k not in set(a[2:])]
  from hkguides import ask
  ask(a[1],ll)
