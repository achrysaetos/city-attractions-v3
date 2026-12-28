from sample import *
from collections import defaultdict
from shadow import evaluate
from functools import lru_cache
@lru_cache
def sources(c):
 return {o['key']for r in candidates(c).values()for o in r['obs']}
def getct(c,t):
 d={}
 for f in sorted((root.parent/f'atlas2/raw/ct/{c}').glob(t+'*.json')):
  p=load(f)
  for o in p.get('rows',[]):
   if not o.get('poiId') or not o.get('commentCount') or not o.get('commentScore'):continue
   k='c'+str(o['poiId']);d[k]={**o,'key':k,'name':o.get('name',o.get('poiName')),'v':o['commentCount'],'r':o['commentScore'],'platform':'c','listpage':p['url'],'date':p['accessed'][:10]}
 return d
def postal(s):return re.findall(r'(?<!\d)(\d{6})(?!\d)',s)
def text(s):
 s=s.casefold().replace('rd.','rd').replace('street','st').replace('road','rd')
 return ''.join(x for x in s if x.isalnum())
def check():
 with open('ct_sights.tsv','w')as sf, open('ct_food.tsv','w')as ff:
  for c in ('sg','tw','hk','sh','bj','sz','ty','ky','os'):
   prev=sources(c)
   for k,o in getct(c,'s').items():
    if k in prev:continue
    print(c,k,o['name'],o['r'],o['v'],o.get('districtName',''),o.get('openStatus'),sep='\t',file=sf)
   if c not in ('sg','hk'):continue
   for k,o in getct(c,'r').items():
    if k in prev:continue
    adr=o.get('address','');nm=o['name']; hits=[]
    for tid,r in vis[c].items():
     if r['group']!='F' or any(a['type']=='c'for a in r['proof']):continue
     signs=[text(nm) in text(v) or text(v) in text(nm) for v in [r['name'],r['native']]+r['aliases'] if len(text(v))>2]
     pc=bool(set(postal(adr))&set(postal(r['addr'])))
     hn=re.findall(r'\b\d{1,3}[a-z]?\b',adr.lower())
     shape=any(h in r['addr'].lower() for h in hn) and any(t.lower() in r['addr'].lower() for t in re.findall(r'[A-Za-z]{5,}',adr)if t.lower() not in ('hong','kowloon','kong','singapore'))
     if pc or any(signs) or shape:
      test=evaluate(c,r['group'],candidates(c)[tid]['obs']+[o])
      print(c,k,tid,'risk' if not test else test,o['name'],o['r'],o['v'],adr,r['name'],r['addr'],pc,any(signs),shape,sep='\t',file=ff)
if __name__=='__main__':check()
