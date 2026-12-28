from deepen import *
def facts(t):
 p=nextjs(t)['initialState']
 d=p.get('poiDetail') or {}
 z=ct_detail(t).get('record',{})
 details=p.get('poiCommentInfo') or {}
 res={m:{} for m in 'srp'}
 for section in d.get('subModuleList',[])+[dict(d.get('restaurantRecommend') or {},subType='nearbyRestaurant'),dict(d.get('sightRecommend') or {},subType='nearbySight')]:
  typ={'nearbySight':'s','nearbyRestaurant':'r','nearbyShop':'p'}.get(section.get('subType'))
  if not typ:continue
  for a in section.get('itemList',[]):
   try:
    id=a['poiId'];v=int(a.get('commentCount'));r=float(a.get('score'))
    if v and r and id:
     line=dict(poiId=id,commentScore=r,commentCount=v,name=a['name'],kind=typ,detailUrl=(a.get('jumpUrl') or '').split('?')[0],tags=a.get('tags') or [],dist=a.get('distanceDesc') or '')
     if id not in res[typ] or not res[typ][id]['dist']:res[typ][id]=line
   except (TypeError,ValueError,KeyError):continue
 return dict(record=z,info=select(details,'name commentScore commentCount'),related={k:list(v.values()) for k,v in res.items()})
def getrecs(c,f,limit=100):
 s=ct_rows(c,'s')
 d=all_rows(c)
 q=[a for a in s if a.get('commentCount',0)>=60 and a.get('detailUrl') and a.get('districtName')==CN[c] and ' · ' not in a.get('poiName','')]
 q.sort(key=lambda x:(bool(x.get('commentScore')),-x.get('commentCount',0)))
 print('sample',utc(),c,len(q),flush=True)
 for i,a in enumerate(q[:limit]):
  pid=str(a['poiId'])
  out=f.page('raw/ct/'+c+'/linked/'+pid+'.json',a['detailUrl'],facts,'at' if a['poiId']==75611 else None)
  if not out:continue
  if not a.get('commentScore'):
   print('check',a['poiName'],out.get('info'),flush=True)
  if i%20==0:print(i,'linked',utc(),c,'new eligible',counts(c),flush=True)
def read(c,k):
 known={x.get('poiId') for x in ct_rows(c,k)+supplementary(c,k)+supplement2(c,k)}
 data={}
 for file in sorted(Path('raw/ct/'+c+'/linked').glob('*.json')):
  obj=load(file)
  for q in obj['related'][k]:
   pid=q['poiId']
   if pid in known:continue
   if pid not in data:
    data[pid]=dict(q,catpage=obj['source'],date=obj['accessed'][:10],page=1002)
 return list(data.values())
def counts(c):
 return [len([x for x in read(c,k) if qualifies(dict(r=x['commentScore'],v=x['commentCount']),c)]) for k in 'srp']
if __name__=='__main__':
 f=Fetch(3.1)
 for mode in sys.argv[1:]:
  if mode=='szplus':
   add_lists('sz','r',161,250,f)
   verify('sz','r',f)
  else:
   city,lim=mode.split(':')
   getrecs(city,f,int(lim))
