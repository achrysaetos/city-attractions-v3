"""Independent of uploaded guide rankings. Find separate records with the same name and language-boundary aliases. No automatic merges."""
from quality import *
from qc import Q,save,rows,loc,rx
from pypinyin import lazy_pinyin
import pathlib
def cleanforms(c,n):
 if not n or n=='-':return []
 en=fold(n).strip()
 out=[norm(n)]
 a=re.sub(r'(?:\s*[（(].{1,42}?[)）]|\s*[,，·•].*)$','',en).strip()
 b=re.sub('^the |^'+names[c].lower()+r' | *(?:restaurant|island|temple|shrine|museum|park|street|market|district|promenade|main store|official|gallery|garden|shop)$','',' '.join(a.split())).strip()
 if len(norm(a))>=3:out.append(norm(a))
 if len(norm(b))>=6:out.append(norm(b))
 if c in cn+['tw','hk'] and re.search('[一-龥]',n):
  q=re.sub(r'[^(（]*[（(](.+)[)）]','',n)
  q=re.sub(r'[^一-龥]','',q)
  if len(q)>=2:out.append(norm(''.join(lazy_pinyin(q))))
 if len(norm(n))>=9:
  l=re.sub('(?: lane| street| road| mall| park| complex| district| market| visit| district| hall| museum| experience| tour| temple| shrine)$', '',en)
  if l!=en and len(norm(l))>=4:out.append(norm(l))
 return list(dict.fromkeys(k for k in out if len(k)>=2))
def risk(c):
 q=Q(c)
 def alln(x):
  return list(dict.fromkeys([s for s in ([*x['alt'],*q.notes.get(x['key'],[])[3:5]]) if s and s!='-']))
 exact=defaultdict(set);ref=defaultdict(set);nms={};raw={}
 pool=[x for x in q.arr if x['g']!='X']
 for x in pool:
  z=x['key']; values=alln(x)
  nms[z]=values
  for val in values:
   word=norm(val)
   if len(word)>=2:exact[word].add(z)
   for k in cleanforms(c,val):ref[k].add(z)
  for o in x['obs']:raw[o['key']]=z
 suggest=defaultdict(set)
 for ix,k in [(exact,'Exact'),(ref,'Variant')]:
  for keys in ix.values():
   if 2<=len(keys)<=16:
    for a,b in itertools.combinations(sorted(keys),2):suggest[(a,b)].add(k)
 # In the original individual directories the external reference may denote an entirely different business. Use for identifying discrepancies only.
 for file in sorted((root.parent/'atlas2/raw/wl'/c).glob('*.json')):
  for r in read(file).get('rows',[]):
   k=raw.get('w'+str(r.get('id')));v=raw.get('t'+str(r.get('tripadvisorLocationId')))
   if k and v and k!=v:suggest[tuple(sorted([k,v]))].add('Crosslink')
 selected=set(q.notes)
 def make(a,b,kind):
  x=q.d[a];y=q.d[b]
  dist=loc(q.pins[a],q.pins[b])if x.get('lat') and y.get('lat')else -1
  inp=x['obs']+y['obs'];valid={}
  for o in sorted(inp,key=lambda z:(-z['v'],z['key'])):valid.setdefault(o['platform'],o)
  cross=len(valid)>max(len(x['obs']),len(y['obs']))or(set(u['platform']for u in x['obs'])!=set(u['platform']for u in y['obs']))
  if not cross and not(a in selected and b in selected):return None
  primary=bool(x['band']);secondary=bool(y['band'])
  now=evaluate(c,x['g'],list(valid.values()))
  first=a in selected or b in selected
  less=first and not now['band']
  more=not (primary or secondary) and bool(now['band'])
  tag='Both' if a in selected and b in selected else 'Risk' if less else 'Miss' if more else 'Evidence' if first else 'Other'
  if not(first or more or x['g']=='A'and y['g']=='A'):return None
  if dist>2800 and not('Exact'in kind or 'Crosslink'in kind or a in selected and b in selected):return None
  if dist>1100 and 'Exact'not in kind and 'Crosslink'not in kind and tag not in ('Miss','Risk','Both'):return None
  text=q.notes[a][3]if a in selected else x['name']
  return [tag,a,b,x['g']+y['g'],dist,'+'.join(sorted(kind)),text[:69],y['name'][:69],x['r'],x['v'],y['r'],y['v'],now['band']or'-',round(now['q'],4)]
 data=[]
 for (a,b),reason in suggest.items():
  def priority(k):return (k in selected,bool(q.d[k]['band']),q.d[k]['v'])
  if priority(a)<priority(b):a,b=b,a
  row=make(a,b,reason)
  if row:data.append(row)
 save(f'qa/{c}.aliasrisk.tsv',sorted(data,key=lambda r:(['Risk','Both','Miss','Evidence','Other'].index(r[0]),r[4])))
 print(c,dict(Counter(q[0]for q in data)),flush=True)
if __name__=='__main__':
 for c in sys.argv[1:]or names:risk(c)
