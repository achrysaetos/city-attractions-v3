from pathlib import Path
from citypage import *
def allrecords(c):
 return {q['url']:q for p in sorted((Path('evidence')/c).glob('*.json'))if(q:=json.loads(p.read_text()))}
def findlinks(c):
 refs={}
 for d in allrecords(c).values():
  for h,n in d.get('related',{}).items():
   if h not in refs or len(n)>len(refs[h]):refs[h]=n
 return refs
if __name__=='__main__':
 c=sys.argv[1];mode=sys.argv[2]if len(sys.argv)>2 else 'program'
 inside=sys.argv[3]if len(sys.argv)>3 and sys.argv[3]!='-' else ''
 pattern=sys.argv[4]if len(sys.argv)>4 else TAGS if mode in ['program','groups'] else '.'
 for u,d in allrecords(c).items():
  if inside not in u:continue
  if mode=='facts':
   if d['category']!='detail':continue
   print(u,d['schema'][:1],d['scores'][:4])
   print(*[k for k in d.get('visitor_facts',[]) if re.search(pattern,k,re.I)],sep='\n')
   continue
  if mode in ['data','case']:
   if mode=='case' and d['category']!='detail':continue
   print(u)
   for r in d.get('schema',[]):
    if re.search(pattern,str(r),re.I):print(r.get('name'),r.get('rating'))
   for r in d.get('card_data',[]):
    if re.search(pattern,str(r),re.I):print(r.get('prod_oid'),r.get('name','')[:75],r.get('rating_star'),r.get('rating_count'))
   continue
  if mode=='index': print(d['category'],u,d['title'][:70]);continue
  print('Page',u)
  for h,n in d['related'].items():
   ll=d.get('card_labels',{}).get(h,n)
   if not re.search(pattern,h+' '+ll,re.I):continue
   status=bool(re.search(r'/(?:activity|product)/|-t[0-9]+/',h))
   if mode=='groups' and status:continue
   if mode=='program' and not status:continue
   print(h.split('.com/')[-1],ll[:107])
