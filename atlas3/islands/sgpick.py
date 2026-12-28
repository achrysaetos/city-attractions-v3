from intelligence import *
from review import coverage
from functools import lru_cache
from urllib.parse import quote,urlsplit
def getdocs():return docmap('sg')
getdocs=lru_cache(maxsize=None)(getdocs)
@lru_cache(maxsize=150)
def guide(k):
 d=getdocs();u=d.get(k,k)
 if not u.startswith('http'):return ''
 m,b=fetch(u)
 if not b or m.get('code')!=200:return ''
 if re.fullmatch(r's\d+',k):return next(s for i,url,s in rows('sg.travel.tsv')if url==u)
 return textbody(tree(b))
def lnk(k,pat='.',skip=0,limit=11):
 u=getdocs()[k]
 return [(i,l[:45],v[:95])for i,(l,v) in enumerate(links(u)) if l and re.search(pat,l+' '+v,re.I)][skip:skip+limit]
def show(ks):
 for k in ks:
  s=guide(k)
  if not s:print(k,'empty');continue
  want=os.getenv('PAT','')
  if '|' in k:k,want=k.split('|',1)
  print(k,s[int(os.getenv('A',0)):int(os.getenv('A',0))+int(os.getenv('L',280))])
if __name__=='__main__':
 ks=sys.argv[1:]
 if os.getenv('PAT'):
  for k in ks:
   print(k)
   for i,l,u in lnk(k,os.getenv('PAT'),int(os.getenv('A',0)),int(os.getenv('N',8))): print(i,l,u[:int(os.getenv('L',54))])
 else:show(ks)
