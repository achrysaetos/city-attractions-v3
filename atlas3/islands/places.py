import json,os,pathlib,unicodedata,re,sys,csv,itertools,math
from collections import Counter,defaultdict
from functools import lru_cache
P=pathlib.Path(__file__).parent.resolve()
sys.path.insert(0,str(P/'lib'))
from rapidfuzz import fuzz,process
from opencc import OpenCC
ct=OpenCC('t2s')
def rows(f):
 if not pathlib.Path(f).exists():return []
 return [r for r in csv.reader(open(f),delimiter='\t',quoting=csv.QUOTE_NONE) if r and not r[0].startswith('#')]
def savetab(f,rs):
 with open(f,'w') as dest:
  for row in rs:
   assert row and not any('\n' in str(x) or '\t' in str(x) for x in row)
   print(*row,sep='\t',file=dest)
def load(c,folder='pool'):
 path=P.parent/folder/f'{c}.json'
 if not path.exists():path=P.parent/'screen'/f'{c}.json'
 return json.load(open(path))
@lru_cache(400000)
def norm(s):
 s=unicodedata.normalize('NFKD',s).casefold().replace('&',' and ').replace('’','').replace("'",'')
 s=''.join(x for x in s if not unicodedata.combining(x));s=re.sub(r'\b(?:the|hong kong|singapore|taipei|hk|taiwan)\b',' ',s)
 return ' '.join(re.sub(r'[^a-z0-9\u3400-\u9fff]+',' ',ct.convert(s)).split())
def strip(s):return norm(s).replace(' ','')
def nforms(names):
 result=[]
 for s in names:
  if not s:continue
  ss=norm(s)
  if len(ss)>2:result.append(ss)
  for chunk in re.findall(r'[a-z0-9][a-z0-9 ]{2,}|[\u3400-\u9fff]{2,}',ss):
   if len(chunk.strip())>=3:result.append(chunk.strip())
 return list(dict.fromkeys(result))
def place_map(data):
 dm=defaultdict(list)
 for d in data:
  for form in nforms(d['alt']):dm[form].append(d['key'])
 return dm
def knn(names,dm,limit=3):
 res={};allnames=list(dm)
 for name in dict.fromkeys(names):
  variants=nforms([name])
  for j,f in enumerate(variants):
   for s,r,i in process.extract(f,allnames,scorer=fuzz.ratio,limit=limit+2):
    for k in dm[s]:res[k]=max(res.get(k,0),r if j==0 else r-1)
   for s,r,i in process.extract(f,allnames,scorer=fuzz.WRatio,limit=limit):
    if r<60 or s==f:continue
    rate=r-.09*abs(len(f)-len(s))-3
    for k in dm[s]:res[k]=max(res.get(k,0),rate)
 return sorted(res.items(),key=lambda p:-p[1])[:limit]
def qnames(d):return d['name']+(' '+d['native'] if d['native'] and d['native'] not in d['name'] else '')
def testmatch(c,mode='seeds'):
 seeds=rows(c+'.seeds.tsv') if mode=='seeds' else [[o['key'],o['name'],''] for o in json.load(open(c+'.ta.json')) if o['key'].startswith('t')]
 data=load(c);dc={d['key']:d for d in data};dm=place_map(data);saved={}
 for i,(g,n,a) in enumerate(seeds,1):
  key=str(i) if mode=='seeds' else g
  matches=knn([n,a],dm)
  saved[key]={'n':n,'g':g,'a':a,'matches':[[k,round(r,1),qnames(dc[k]),dc[k]['area']] for k,r in matches]}
 json.dump(saved,open(f'{c}.{mode}.matches.json','w'),ensure_ascii=False,indent=1)
def matches(c,mode,start,end,leng):
 saved=json.load(open(f'{c}.{mode}.matches.json'))
 for i,(key,rec) in enumerate(saved.items(),1):
  if i<start or i>end:continue
  print(key,rec['n'],'|',' | '.join(k+' '+(str(round(r))+' '+n[:leng] if r!=100 else '✓ '+n[:leng])+' @'+a[:5] for k,r,n,a in rec['matches'] if r>=45 or rec['matches'][0][0]==k)[:280])
def nearby(c,*patterns):
 dd=load(c);pat=re.compile('|'.join(patterns),re.I)
 for d in dd:
  if any(pat.search(n) for n in d['alt']):
   print(d['key'],d['g'],d['r'],d['v'],d['state'][:2],d['area'],qnames(d),str(d['alt'])[1:-1][:55] if len(d['alt'])>1 else '')
if __name__=='__main__':
 op,c=sys.argv[1:3]
 if op=='make':
  for cc in c.split(','):testmatch(cc,sys.argv[3])
 elif op=='match':matches(c,sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]) if len(sys.argv)>6 else 30)
 elif op=='find':nearby(c,*sys.argv[3:])

def unavailable(c):
 return {s for k,o,why in json.load(open('../pool/'+c+'.out.json'))if why=='Closure flag' for s in [k,o['key']]}
