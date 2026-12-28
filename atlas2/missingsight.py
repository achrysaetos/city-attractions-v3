from visitcheck import *
def discover(city):
 d=all_rows(city)
 for a in ct_rows(city,'s'):
  k='c'+str(a['poiId'])
  if a.get('districtName')!=CN[city] or (a.get('commentCount') or 0)<50 or k in d or not a.get('businessId'):continue
  yield a,k
if __name__=='__main__':
 f=Fetch(3.8)
 for c in ('sz','bj','sh'):
  for a,k in discover(c):
   mid=a['businessId'];dest=file(c,k)
   row=f.page(dest,'https://gs.ctrip.com/html5/you/sight/'+CT[c]+'/'+str(mid)+'.html',facts)
   obj=row.get('record')or {}
   print(utc(),c,k,a['poiName'],obj.get('poiName'),obj.get('commentScore'),obj.get('commentCount'),obj.get('openStatus'),flush=True)
