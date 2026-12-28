"""Check rejections for references to alternatives that no longer appear."""
from qc import *
from collections import Counter
import unicodedata
def norm0(q):
 return re.sub(r'[^0-9a-z\u4e00-\u9fff\u3040-\u30ff]+',' ',unicodedata.normalize('NFKD',q).encode('utf8').decode().casefold().replace('\u0304','').replace('\u0301','').replace('\u0300','').replace('\u0308','')).strip()
def sweep(c):
 a=Q(c)
 dropped=[k for ids,_ in rows(f'staging/{c}.drop.tsv')for k in ids.split()]
 orig={k:[n,local,tag]for k,g,grade,n,local,tag,why,tip,web in rows(f'blind/{c}/team/{c}.picks.tsv')}
 base={k:q for name in ['blind/'+c+'/team','staging'] for suffix in ['reject','drop'] for keys,q in rows(name+'/'+c+'.'+suffix+'.tsv') for k in keys.split()if k not in a.notes}
 dc=Counter(w for v in orig.values()for w in set(norm0(' '.join(v)).split()))
 terms={}
 for k in dropped:
  if k not in orig:continue
  eng,local,tag=orig[k]; val=norm0(eng);hidden=set()
  for n in [1,2,3]:
   w=val.split()
   for i in range(len(w)-n+1):
    q=' '.join(w[i:i+n])
    if n>1 and len(q)>=6 or n==1 and len(q)>=4 and dc[q]<=1:hidden.add(q)
  if len(local)>2:hidden.add(norm0(local))
  terms[k]=hidden
 hits=[]
 for k,t in terms.items():
  for v,s in base.items():
   if k==v or v in dropped:continue
   found={term for term in t if ' '+term+' 'in ' '+norm0(s)+' '}
   if found:hits.append([c,k,orig[k][0],v,a.d.get(v,{}).get('name',''),max(found,key=len),s])
 return hits
if __name__=='__main__':
 allhits=[z for c in 'sh ty ky os sz bj tw hk sg'.split()for z in sweep(c)]
 save('independent/decisions.tsv',allhits)
 for c,k,title,v,name,term,msg in allhits:print(c,term,v,name[:26],msg[:112])

