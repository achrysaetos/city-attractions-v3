from comparison import *
from rapidfuzz import process,fuzz
from opencc import OpenCC
from pypinyin import lazy_pinyin
oc=OpenCC('t2s')
@lru_cache(None)
def simp(x):return oc.convert(ud.normalize('NFKC',x or'').casefold())
@lru_cache(None)
def py(x):return norm(''.join(lazy_pinyin(x)) if re.search(r'[\u3400-\u9fff]',x)else x)
# The only fully automatic grouping is punctuation/script variants with the same detail and category.
def organize():
 mset=defaultdict(list)
 for m in ms:
  mset[(m['topic'],norm(simp(m['searchName'])),norm(simp(m['detail'])))].append(m)
 def order(v):return (-len({guides[m['guide']]['family']for m in v if m['guide']in direct}),-sum(m['guide']in direct for m in v),-len(v),v[0]['mention'])
 units={}
 for c in 'ASFRE':
  for i,b in enumerate(sorted([j for (t,_,_),j in mset.items()if c==t],key=order),1):
   k=c+str(i)
   units[k]=[m['mention']for m in b]
 save('work/units.json',units)
 print(Counter(x[0]for x in units),len(units))
 return units
subs=[
 (r'\bcentre\b','center'),(r'\bthe\b',''),(r'[&＆]',' and '),(r'\b(rd[.]?|lu)\b','road'),(r'\b(st[.]?|jie)\b','street'),(r'\bno\.?\s*(?=\d)',''),(r'\b(historic|scenic|old) (town|village)\b',r'\2'),(r'\bwater ?town\b','town'),
 (r'（.*',''),(r'徒歩.*',''),(r'\b(old|former) french concession\b','french concession'),(r'\b(nanking)\b','nanjing'),(r'\bjiang an\b','jingan')]
cnterms=['上海市','上海','有限公司','分公司','饭店','大酒店','酒家','餐厅','餐馆','饭馆','小吃店','面馆','面馆','小笼馆','美术馆','艺术馆','博物馆','商场','商业中心','百货','购物中心','旗舰店','总店','老店','步行街','街道','公园','花园','园区','古镇','风景区','旅游景区','旅游度假区','老街','寺庙','寺','路','街','茶馆','酒吧','咖啡','馆','店','园','区','厅','场','市场','中心','楼']
enterms=r'(?:former|site of|residence of|historic|shanghai|historic district|old town|water town|museum|art museum|art gallery|park|garden|botanical garden|temple|shopping (?:mall|center)|restaurant|hotels?|vegetarian|mall|noodles?|house|bar|store|flagship|beer|market|gallery|district|cocktail|company|street|antique|food|road|chinese|coffee|café|cafe|bistro|dumpling(?:s)?|bakery|bookstore|brand|cuisine)'
def chunks(s):
 v=simp(s)
 yield v
 for sub,repl in subs:v=re.sub(sub,repl,v)
 yield v
 for x in re.split(r'\s*[()（）,，・·\[\]【】:「」/｜|、]|\s+-\s+',v):
  if len(x.strip())<2:continue
  yield x.strip()
  for p in re.findall(r'[\u3400-\u9fff]+|[a-zÀ-ÿ0-9](?:[a-z0-9À-ÿ #&.é’\'-]*[a-z0-9À-ÿ])?',x):
   yield p
def forms(seq,full=True):
 scores={}
 def give(n,v):
  if len(n)<2 or n in ['lu','上海','上海市','上海店','店铺','总店','本店','黄浦','shanghai','shanghaishi','museum','hotel','shanghaichina','park','restaurant','street','market','art','bar','club','garden','temple','gallery','cafe','购物中心','公园','博物馆','china','coffee','dumplings','mall','tour','store','shopping','dining','food','center','chinafood','foodcourt','china','chinaart','road','riverside']:return
  scores[n]=max(scores.get(n,0),v)
 for a in seq:
  if not a:continue
  v=norm(simp(a));give(v,1000);give(py(v),935)
  for raw in set(chunks(a)):
   t=norm(raw);w=1000 if t==v else 925
   give(t,w);give(py(t),w-60)
   if not full:continue
   stripped=re.sub(r'^(?:上海市?|shanghai\s+)|\bshanghai$','',raw.strip()).strip()
   for variant in (raw.strip(),stripped):
    cand=re.sub(r'(?:'+('|'.join(cnterms))+r')$','',variant)
    if cand==variant:cand=re.sub(r'^(?:'+enterms+r')\b|\b'+enterms+'$','',variant).strip()
    for each in set((variant,cand)):
     y=norm(each)
     if y==t or len(y)<(2 if re.search('[\u3400-\u9fff]',y)else 4):continue
     give(y,w-83);give(py(y),w-161)
    if re.search(r'[\u3400-\u9fff]',variant):
     for pat,repl in [('路$','road'),('街$','street'),('寺$','temple'),('公园$','park'),('古镇$','town'),('博物馆$','museum'),('花园$','garden')]:
      if re.search(pat,variant):give(py(re.sub(pat,'',variant))+repl,832)
 return scores
def index():
 seen=defaultdict(dict)
 def put(k,raw,mult=1):
  for t,s in forms(sorted(set(raw)-{'',None})).items():seen[t][k]=max(seen[t].get(k,0),int(s*mult))
 for k,x in pool.items():
  a=picked.get(k,{})
  put(k,[names[k],x['name'],x['native'],a.get('native'),*x['alt'],*a.get('aliases',[]),*(z.get(t)for z in x['obs']for t in ('name','native'))])
 for k,z,*mode in out:
  if k in pool:put(k,[z.get('name'),z.get('native')],0.94)
 for i,(t,s,j)in enumerate(seeds,1):
  for alias in challenges.get(i,('',))[0].split():
   k=obs.get(alias,alias)
   if k in pool:put(k,[s,j],0.89)
 save('work/search.json',seen);print('index',len(seen))
 return seen
def propose():
 u=organize()
 ix=index()
 words=sorted(ix)
 @lru_cache(None)
 def match(s):
  if len(s)<4:return [(s,100,0)]if s in ix else []
  pairs=process.extract(s,words,scorer=fuzz.ratio,score_cutoff=70 if len(s)>=6 else 79,limit=9)
  return pairs
 results={};al=defaultdict(list)
 for k,ids in u.items():
  m=byid[ids[0]];sc=defaultdict(list)
  tests=forms(list(dict.fromkeys(n for p in ids for n in (byid[p]['sourceName'],byid[p]['searchName']))))
  for term,t in tests.items():
   if len(term)>=(2 if re.search('[\u3400-\u9fff]',term)else 5)and t>=830:al[term].append(k)
   for word,r,j in match(term):
    if r<100 and (len(term)<4 or not re.search('[\u3400-\u9fff]',term)and len(term)<5):continue
    for cand,score in ix[word].items():
     p=pool[cand]
     g=7 if p['g']==k[0]else 1 if p['g']in 'ASRE'and k[0]in 'ASRE'else -7
     sc[cand].append((round((r-100)*1.5+(.46*t+.54*score)/10+g,1),term,word))
  results[k]=sorted([[*max(values),q]for q,values in sc.items()],key=lambda v:(-v[0],-pool[v[-1]]['v']))[:15]
 save('work/bridge.json',{v:ks for v,ks in al.items()if len(ks)>1})
 save('work/pairs.json',results)
 print('Suggestions',Counter(int(x[0][0]//10)*10 if x else 0 for x in results.values()))
if __name__=='__main__':propose()
