"""Second review pass. Use only after first batch has completed."""
from enrich import *
CNAME.update({c:'China' for c in CN})
def lists(f,c):
 if c in CN:
  loc=CITIES[c]
  for p in range(1,8 if c=='sz' else 4):
   url=HR+'China/cities/'+quote_plus(loc)+'/all'+('/'+str(p) if p>1 else '')
   obj=f.page(keydir(c,loc,'r',p),url,parse_directory,'top' if c=='sh' and p==1 else None)
   if not obj or not obj.get('rows'):break
   rows=obj['rows']
   print(utc(),c,p,'records',len(rows),rows[-1]['v'],sum(qualifies(a,c) for a in rows),flush=True)
   if not obj['next'] or rows[-1]['v']<=(62 if c=='sz' else 150):break
 elif c=='tw':
  tw=load('raw/top/regions-tw.json')['links']
  opts={'Taipei':13,'New Taipei':6,'Kaohsiung':6,'Taichung':10,'Tainan':7,'Taoyuan City':6,'Hsinchu':3,'Hualien City':2,'Chiayi':2,'Pingtung City':2}
  names=[a for a,b in tw.items() if a!='Travel highlights' and len(a)<25 and 'Taiwan/cities/' in b and b.endswith('intent=highlights')]
  for a in sorted(names,key=lambda a:opts.get(a,1)):
   directory_list('tw',a,opts.get(a,1),'r',f)
  for a in opts:
   if opts[a]>4:directory_list('tw',a,1,'b',f)
 elif c=='ty':
  for a in PLISTS['ty'][:24]:
   directory_list(c,a,4 if a in PLISTS['ty'][:6] else 2,'r',f)
  for a in PLISTS['ty'][:13]:
   directory_list(c,a,2 if a in PLISTS['ty'][:6] else 1,'b',f)
 else:
  for ind,n in zip('rb',{'os':(18,8),'ky':(16,7),'hk':(19,7),'sg':(22,6)}[c]):
   directory_list(c,PLISTS[c][0],n,ind,f)
def plan(c):
 q=dir_needed(c)
 d=all_rows(c);rr=candidates(c,d)
 if len(rr)<300:raise ValueError(c)
 cut=rr[299]['base']-(0.028 if c not in CN else 0.012)
 if c=='sz':cut=0
 print(utc(),c,'potential',len(q),'cut',cut,'likely',sum(get_score(a)>=cut for a in q),'new',[(a['name'][:20],a['v'])for a in q[:5]],flush=True)
 return cut
if __name__=='__main__':
 f=Fetch(10.1)
 if sys.argv[1].startswith('-'):
  from go_enrich import getlinks
  f.page('raw/top/regions-cn.json',HR+'China',getlinks)
 for arg in sys.argv[1:]:
  c=arg.lstrip('+-')
  if arg[0]!='-':lists(f,c)
  cut=plan(c)
  if arg[0]!='+':fetch_batch(f,c,cut)
 print(utc(),'end',flush=True)
