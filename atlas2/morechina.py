from ctmore import *
from geography import *
def fetch(city,f):
 needed=[x for x in ct_rows(city,'s') if not x.get('commentScore') and x.get('commentCount',0)>50]
 for x in needed:
  pid=x['poiId']
  if not ct_dfile(city,pid).exists():
   h=f.page(ct_dfile(city,pid),ct_source(city,'s',x),ct_detail)
   d=h.get('record') or {}
   print(city,x['poiName'],pid,d.get('poiId'),d.get('commentScore'),d.get('commentCount'),flush=True)
 existing={x.get('businessId') for x in ct_rows(city,'s')}
 for bid,name in load('raw/ct/'+city+'/links.json')['rows'].items():
  if int(bid) in existing:continue
  url=CTPATH+'sight/'+CT[city]+'/'+bid+'.html'
  out=f.page(f'raw/ct/{city}/also/{bid}.json',url,ct_detail)
  rec=out.get('record',{})
  print(city,bid,name,rec.get('poiName'),rec.get('poiId'),rec.get('commentScore'),rec.get('commentCount'),flush=True)
def unq_name(x):
 n=x.get('name') or ''
 return re.split('[（(·•]',n)[0].strip().lower()
def extra_list(city,f,start,end):
 ct_collect(city,'r',end,start=start,fetch=f)
if __name__=='__main__':
 f=Fetch(5.1)
 for c in ['sz','bj']:fetch(c,f)
 extra_list('sz',f,91,160)
