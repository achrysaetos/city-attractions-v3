from sourcecheck import *
from functools import cache
@cache
def initial(c):
 d={}
 for r in sorted((root.parent/f'atlas2/agents/japan/jalan/{c}/page').glob('*.json')):
  x=load(r)
  for y in x.get('rows',[]):
   y=dict(y,native=y['name'],source='Jalan',platform='j',cat=y['tags'].split('、'),kind='r'if '/gourmet/'in y['url']else's',listpage=x['url'],date=x['date'],location=y['region'])
   if y['key']not in d or d[y['key']]['v']<y['v']:d[y['key']]=y
 for y in load(f'japan/{c}.indexes.json'):
  if y['key'][0]!='j':continue
  if y['key'] not in d or d[y['key']]['v']<=y['v']:d[y['key']]=y
 return d
def tok(s):return re.sub('(?:大阪市立|京都市立|東京都立|京都|大阪|東京|新宿|上野|浅草|銀座|池袋|渋谷|本店|梅田|祇園|体験|茶道|忍者|神社|博物館|美術館|庭園|公園|商店街|ラーメン|ホテル|osaka|kyoto|tokyo|shibuya|shinjuku|ginza|akihabara)','',slug(s))
def bits(z,n):
 return {z[i:i+n] for i in range(len(z)-n+1)}
def review(c,out):
 v=vis[c]
 cand=candidates(c)
 obs={o['key']for p in cand.values()for o in p['obs']}
 ds=initial(c)
 print(c,len(ds),len(set(ds)-obs))
 look=defaultdict(set);terms={}
 for k,p in cand.items():
  if p['g']=='X' or not p.get('lat') or any(o['key'].startswith('j')for o in p['obs']):continue
  terms[k]=[tok(s)for s in (p['alt'] +([v[k]['name'],v[k]['native']]if k in v else []))if len(tok(s))>=2]
  for t in terms[k]:
   for i in bits(t,2):look[i].add(k)
 for j,y in ds.items():
  if j in obs or not y.get('r') or not y.get('v'):continue
  t=tok(y['name']); tocheck={k for z in bits(t,2)for k in look[z]}
  for k in tocheck:
   p=cand[k]
   native=v[k]['native']if k in v else p['name']
   ratio=max(SequenceMatcher(None,token,t).ratio()for token in terms[k])
   ainb=max([len(a)for a in terms[k]if a in t] + ([len(t)]if any(t in a for a in terms[k])else[0]))
   revised=evaluate(c,p['g'],p['obs']+[y])
   state='lower' if k in v and not revised else 'higher' if k not in v and not p['band']and revised else 'extra' if k in v else ''
   if state and (ratio>.55 or ainb>=3 or (state in ('lower','higher')and ainb>=2)):print(c,state,k,j,native,y['name'],y['r'],y['v'],y['location'],p['name'],p['r'],p['v'],round(ratio,2),sep='\t',file=out)
if __name__=='__main__':
 with open('jp_extra.tsv','w') as f:
  for c in ['ty','os','ky']:review(c,f)
