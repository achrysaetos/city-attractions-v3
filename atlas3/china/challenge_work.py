from query import *
from collections import Counter,defaultdict
import unicodedata,difflib
def norm(s):
 x=unicodedata.normalize('NFKD',s.lower())
 x=re.sub(r'\b(?:the|of|in|at|and|de|city)\b|[·.\-]','',x)
 return ''.join(z for z in x if z.isalnum())
def variants(x,c):
 x=x.lower()
 city,zh=dict(sh=('shanghai','上海'),bj=('beijing','北京'),sz=('shenzhen','深圳'))[c]
 yield norm(x)
 x=re.sub(fr'{city}|{zh}市?', '',x)
 yield norm(x)
 z=re.split(r'\(|（|·|【|,',x)[0]
 yield norm(z)
 for suff in ['景区','風景區','风景区','公园','馆','旅游区','店','古镇','古城','总店','站','总站','旗舰店','大厦','中心','美术馆','观光厅','区','旅游度假区','商业街','村','街','路','本店','店','中心','分店',' branch',' park',' temple',' museum',' district',' shopping mall',' restaurant',' market',' mall',' street',' beach',' ancient town',' village',' theatre',' theater',' area']:
  if x.endswith(suff):yield norm(x[:-len(suff)])
def trigrams(z):
 l=2 if any('\u3400'<=a<='\u9fff' for a in z) else 3
 return {z[k:k+l] for k in range(max(0,len(z)+1-l))}
def run(c,display=False):
 idx=defaultdict(set);ns={};cand={}
 for x in pool(c):
  k=x['key'];cand[k]=x
  names=set(x['alt']+[x['native'],x['name']]);names={a for a in names if a}
  raw={norm(y) for y in names};var={v for a in names for v in variants(a,c) if len(v)>=2}
  ns[k]=(raw,var)
  for t in {ti for v in var for ti in trigrams(v)}:idx[t].add(k)
 rows={}
 for i,s in enumerate(Path(c+'.seeds.tsv').read_text().splitlines(),1):
  g,en,zh=s.split('\t')
  raw={norm(z) for z in [en,zh]};var={v for a in (en,zh) for v in variants(a,c) if len(v)>=2}
  keys=Counter(k for t in {ti for v in var for ti in trigrams(v)} for k in idx[t]);rank=[]
  for k,_ in keys.most_common(100):
   x=cand[k]; raw2,var2=ns[k]
   if raw&raw2: score=100
   elif (raw&var2 or var&raw2) and any(len(z)>=3 for z in (raw&var2)|(var&raw2)):score=91
   elif var&var2:score=81
   else:
    score=0
    for a in var:
     if len(a)<2:continue
     for b in var2:
      if not b:continue
      if min(len(a),len(b))>=2 and (a in b or b in a):score=max(score,64+13*min(len(a),len(b))/max(len(a),len(b)))
      elif len(set(a)&set(b))>=min(3,max(len(a),len(b))*.44):
       score=max(score,77*difflib.SequenceMatcher(None,a,b).ratio())
   score+=5 if x['g']==g else -5 if (x['g']=='F')!=(g=='F') else 0
   if score>=52:rank.append((round(score,1),x['v'],k))
  rows[i]=sorted(rank,reverse=True)[:8]
 Path('desk/'+c+'-matches.json').write_text(json.dumps(rows))
def choices(c,start=1,stop=1000,top=2,threshold=0):
 matches=json.load(open('desk/'+c+'-matches.json'))
 d={x['key']:x for x in pool(c)}
 for i,s in enumerate(Path(c+'.seeds.tsv').read_text().splitlines(),1):
  if not start<=i<=stop: continue
  g,en,zh=s.split('\t')
  a=[]
  for kscore,n,k in matches[str(i)][:top]:
   x=d.get(k)
   if not x or kscore<threshold:continue
   a.append(f"{k} {x['g']}{x['state'][0]} {x['native'] or x['name'][:29]} {n}")
   if kscore>=100 and len(a)==1:break
  print(i,g,zh,' | '.join(a) if a else '-')
if __name__=='__main__':
 if sys.argv[1]=='make':
  for c in sys.argv[2:]:run(c)
 else:choices(sys.argv[1],*(int(i) for i in sys.argv[2:]))
