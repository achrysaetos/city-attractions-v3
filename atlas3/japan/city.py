from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
import sys, json, re, unicodedata as ud, math, os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
cities=('ty','ky','os')
def dump(file,obj):
 Path(file).write_text(json.dumps(obj,ensure_ascii=False))
def rows(file,minor=False):
 if not Path(file).exists() and minor:return []
 return [l.split('\t') for l in Path(file).read_text().splitlines() if l and not l.startswith('#')]
def tab(file,values):
 with Path(file).open('w') as f:
  for row in values:
   row=[str(s) for s in row]
   assert not any(('\n'in v or '\t'in v or not v.strip()) for v in row), row
   f.write('\t'.join(row)+'\n')
@lru_cache(None)
def poilist(c):return json.loads(Path(f'../common/geo/{c}-poi.json').read_text())
def osmlink(k):return 'https://www.openstreetmap.org/'+{'n':'node','w':'way','r':'relation'}[k[0]]+'/'+k[1:]
def dist(a,b,x,y):
 if None in [a,b,x,y]:return float('inf')
 return round(111228*math.hypot(a-x,(b-y)*math.cos(math.radians(a))))
def near(c,r,metres=90):
 return sorted([(dist(r['lat'],r['lon'],a[1],a[2]),a) for a in poilist(c) if abs(a[1]-r['lat'])<metres*.00001 and abs(a[2]-r['lon'])<metres*.000015 and dist(r['lat'],r['lon'],a[1],a[2])<metres])
@lru_cache(None)
def candidates(c,source='pool'):
 assert c in cities
 assert source in ['pool','screen','outpool','outscreen']
 out=source.startswith('out')
 filename='../'+source.replace('out','')+'/'+c+('.out' if out else '')+'.json'
 f=json.loads(Path(filename).read_text())
 if out:return f
 return {r['key']:r for r in f}
def statuses(c):
 pairs={k:v for row in rows(c+'.picks.tsv',True) for k,v in [row[:2]]}
 drops={k:'-' for ks,why in rows(c+'.reject.tsv',True) for k in ks.split()}
 return {**pairs,**drops}
def search(c,pat='',src='pool',states=None,g='',sortedby='v',addr=False,lite=False,field=''):
 regex=re.compile(pat,re.I)
 ans=[]
 for r in candidates(c,src).values():
  if states and r['state'] not in states:continue
  if g and r['g'] not in g:continue
  st=str(r[field]) if field else (r['key']+' '+' '.join(r['alt'])+' '+(r['addr'] if addr else ''))
  if regex.search(st):ans.append(r)
 return sorted(ans,key=lambda r:(-r[sortedby],r['key']))
def show(c,pat='',src='pool',states=None,g='',limit=100,web=False,obs=False,addr=False,keys=None,detail=False,field=''):
 ans=search(c,pat,src,states,g,addr=addr,field=field)
 if keys:
  pool=candidates(c,src);ans=[pool[k] for k in keys.split() if k in pool]
 for r in ans[:limit]:
  print(label(r),r['area'] or '-',(r['native'] or '') if r['name']!=r['native'] else '',(' / '.join(r['tags'])[:110] if detail else ''),r['addr'] if addr else '',' '.join([r['url'],r['web']])if web else '')
  if obs:
   for o in r['obs']:print(' ',o['key'],o['r'],o['v'],o['name'],o.get('addr','') if addr else '',o.get('url','') if web else '',(o.get('lat'),o.get('lon')))
 if len(ans)>limit:print('Total',len(ans))
def label(r):
 return ' '.join([r['key'],r['g']+('+' if r['state']=='Review' else '-'),str(r['r'])+'/'+str(r['v']),r['name']])
def tidy(s):
 s=ud.normalize('NFKC',s).casefold().replace('ō','o').replace('ū','u')
 s=re.sub(r"[^a-z0-9ぁ-んァ-ヿ一-鿿々]+",' ',s).strip()
 return s
def flat(s):
 return tidy(s).replace(' ','')
def reduced(s):
 t=tidy(s)
 u=re.sub(r'\b(?:tokyo|osaka|kyoto|japan|japanese|city|prefecture|ward|the|of|at|in|and|store|shop|studio|restaurant|honten|main|branch|flagship|station|street|area|district|head|shrine|temple|building|chome)\b|株式会社|東京|京都|大阪|本店|総本店|[店寺]$',' ',t)
 return flat(u) if len(flat(u))>2 else flat(t)
def aliases(names):
 ret=[]
 for n in names:
  if not n or n=='-':continue
  ret.extend([tidy(n),flat(n),reduced(n)])
 return {n for n in ret if len(n)>=2}
def match(c,questions,depth=4,include_out=True):
 from sklearn.feature_extraction.text import TfidfVectorizer
 import numpy as np
 from difflib import SequenceMatcher
 keyset=candidates(c)
 if include_out:
  keyset={**keyset}
  for k,o,why in candidates(c,'outpool'):
   key=o['key']
   if why not in ['Outside','Closure flag'] or key in keyset:continue
   keyset[key]=dict(o,alt=[o['name'],o.get('native','')],area=why,state='Outside' if why=='Outside' else 'Closed',g='X',tags=o.get('cat',[]))
 names=[];keys=[];us=defaultdict(set);xs=defaultdict(set)
 for k,r in keyset.items():
  a=r['alt']
  us[k]={flat(x) for x in a if x}
  for s in sorted(aliases(a)):names.append(s);keys.append(k)
 v=TfidfVectorizer(analyzer='char',ngram_range=(2,4),lowercase=False,dtype=np.float32,sublinear_tf=True)
 X=v.fit_transform(names)
 query=defaultdict(list);qs=[]
 for i,inn in questions.items():
  xs[i]={flat(a) for a in inn if a and a!='-'}
  for s in sorted(aliases(inn)):query[i].append(len(qs));qs.append(s)
 Y=v.transform(qs)
 ans={}
 for i,q in query.items():
  vals=(Y[q]@X.T).tocoo()
  n=min(len(vals.data),depth*8)
  ix=np.argpartition(-vals.data,n-1)[:n] if n else []
  tops={}
  for j in ix:
   k=keys[vals.col[j]]
   x=names[vals.col[j]]; y=qs[q[vals.row[j]]]
   t=SequenceMatcher(None,x,y).ratio()
   score=float(vals.data[j])*.8+t*.2
   if (x in y or y in x) and min(len(x),len(y))>=3:score=max(score,0.52+0.4*min(len(x),len(y))/max(len(x),len(y)))
   if xs[i]&us[k]:score=1.05
   if score<0.25:continue
   tops[k]=max(score,tops.get(k,0))
  ans[i]=[(k,round(score,3)) for k,score in sorted(tops.items(),key=lambda t:(-t[1],t[0]))[:depth]]
 return ans,keyset
def links(c):
 sets={'seed':{str(i):[s[1],s[2]] for i,s in enumerate(rows(c+'.seeds.tsv'),1)}}
 new=json.loads(Path(c+'.indexes.json').read_text())
 newer=json.loads(Path(c+'.tabelog.json').read_text())
 sets['jal']={o['key']:[o['name']] for o in new if 'linked' not in o and o['v']>=60}
 sets['food']={o['key']:[o['name']] for o in newer}
 questions={k:value for items in sets.values() for k,value in items.items()}
 ans,pool=match(c,questions)
 dump(c+'.matches.json',ans)
 for group,Q in sets.items():
  lines=[]
  for i,q in Q.items():
   matches=ans.get(i,[]);r1=matches[0][1] if matches else 0
   txt=''
   for j,(k,score) in enumerate(matches):
    if j and (score<r1-.25 or r1>1 and score<1):continue
    r=pool[k]
    mark={'Outside':'!','Closed':'#','Review':'+','Below':'.','Unlocated':'?','Scope':'x'}[r['state']]
    txt+=' '+mark+str(j+1)+'='+k+' '+r['name'][:45]+(' / '+str(r.get('area')) if r.get('area') else '')+' '+str(int(score*100))
   lines.append(str(i)+' '+q[0]+' >'+(txt or ' -'))
  Path(c+'.'+group+'.links').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':
 for c in sys.argv[1:]:links(c)
