from extract import *
from places import load,savetab,rows,strip,norm,fuzz
import math
def direct():
 all_rows=defaultdict(dict)
 for m in sorted(metas('guide.michelin.com'),key=lambda m:m['url']):
  u=m['url']
  if '/restaurants' not in u:continue
  d=tree(fetch(u)[1]);h=d.xpath('//div[contains(@class,"js-restaurant__list_items")]//a[contains(@href,"/restaurant/") and contains(@class,"image-wrapper")]')
  c=u.split('/')[3]
  for a in h:
   l=urljoin(u,a.get('href'));box=a.getparent().getparent();uid=box.get('data-id')
   n=clean(box.xpath('.//h3')[0].text_content());s=clean(box.text_content()).split(n,1)[-1].strip()
   row=dict(name=n,url=l,listpage=u,date=m['date'],lat=float(box.get('data-lat')),lon=float(box.get('data-lng')),michelin_id=uid,label=box.get('data-map-pin-name')or'SELECTED',description=s)
   if uid not in all_rows[c]:all_rows[c][uid]=row
 for c,ds in all_rows.items():
  pts=[p for p in load(c) if p['lat'] and p['lon']]
  coslat=math.cos(math.radians(pts[0]['lat']))
  geodel=lambda lat,lon:111195*math.hypot(lat,coslat*lon)
  for r in ds.values():
   nd=strip(r['name']);n0=strip(r['name'].split(' (')[0]);cand=[]
   for p in pts:
    meters=geodel(r['lat']-p['lat'],r['lon']-p['lon'])
    if meters>125:continue
    matches=[max(fuzz.ratio(nd,strip(n)),fuzz.ratio(n0,strip(n.split(' (')[0]))) for n in p['alt']]
    score=max(matches)
    if score>=82 and (score>94 or meters<=55) and len(n0)>=3:cand.append((score-min(meters*.07,7),p['key'],p['name'],round(meters),score))
   cand.sort(reverse=True)
   if cand and (len(cand)==1 or cand[0][0]-cand[1][0]>=7):
    _,key,n,meters,score=cand[0]
    r.update(proposed_key=key,match_name=n,metres=meters,similarity=round(score,2))
   if '/taipei-region/taipei/' in r['url'] or '/hong-kong-region/hong-kong/' in r['url'] or '/singapore-region/singapore/' in r['url']:r['local_page']=True
   else:r['local_page']=False
  vals=sorted(ds.values(),key=lambda r:r['name'])
  print(c,len(vals),Counter((r['label'],r['local_page']) for r in vals),sum('proposed_key' in r for r in vals))
  json.dump(vals,open(c+'.michelin.json','w'),ensure_ascii=False,indent=1)
if __name__=='__main__':direct()
