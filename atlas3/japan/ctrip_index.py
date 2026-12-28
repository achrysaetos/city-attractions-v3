from public import *
from city import candidates,dist,dump
def extract():
 all={c:{} for c in ['ty','ky','os']}
 for u,d in sorted(urls_here('you.ctrip.com')):
  if not paths(u)[1].exists() or '-p' not in u:continue
  C=next((k for k,v in {'ky':'kyoto430','os':'osaka293','ty':'tokyo294'}.items() if v in u),None)
  if not C:continue
  t=tree(u); elems=t.xpath('//script[@id="__NEXT_DATA__"]')
  if not elems:continue
  data=json.loads(elems[0].text)['props']['pageProps']['initialState']['listInitData']['attractionList']
  for a in data:
   r=a.get('card') or {}
   if not r.get('commentCount') or not r.get('commentScore'):continue
   co=r.get('coordinate') or {}
   if co.get('coordinateType')!='WGS84' or r.get('isAdvertisement'):continue
   k='c'+str(r['poiId'])
   if k in all[C]:continue
   if r['districtId'] not in ({'ty':[294],'ky':[430],'os':[293]}[C]):continue
   cat=r.get('tagNameList') or []
   all[C][k]=dict(key=k,name=r['poiName'],r=r['commentScore'],v=r['commentCount'],url=r['detailUrl'].split('?')[0],listpage=u,date=d['date'],cat=cat,kind='s',lat=co['latitude'],lon=co['longitude'],source='Ctrip',platform='c',addr='')
 return all
if __name__=='__main__':
 for c,data in extract().items():
  existing=candidates(c)
  used={o['key']for r in existing.values()for o in r['obs']}|{o['key'] for k,o,w in candidates(c,'outpool')}
  new={k:r for k,r in data.items() if k not in used}
  dump(c+'.ctrip.json',new)
  print(c,len(new),'above 50 reviews',len([o for o in new.values() if o['v']>=50]))
  for o in sorted(new.values(),key=lambda x:-x['v']):
   if o['v']<40:continue
   nn=sorted([(dist(o['lat'],o['lon'],r['lat'],r['lon']),r['key'],r['name'])for r in existing.values() if r['lat']])
   print(o['key'],o['name'],o['r'],o['v'],o['cat'][:2],nn[:1])
