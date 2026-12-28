from query import *
from c_food import candidates
from ta_study import rows
import json
def additional(c):
 new={}
 for x in candidates(c):
  x['joint']=x['key']
  new[x['key']]=x
 pf=Path('desk/fdetail-'+c+'.json')
 if pf.exists():
  for k,z in json.loads(pf.read_text()).items():
   if z.get('error') or not z.get('lat'):continue
   z['joint']={'c11084609':'t1052779'}.get(k,k)
   z['closed']=False;z.pop('gcj',None)
   new[k]=z
 tours={'p11479212':('Shanghai Street Eats Breakfast','陕西南路地铁站附近','https://untourfoodtours.com/shanghai-street-eats-breakfast/'),'p13075817':('Shanghai Coffee and Breakfast Tour','武定路地铁站','https://lostplate.com/shanghai-breakfast-food-tour/'),'p11894570':('Beijing Hutong Evening Food Tour','什刹海地铁站','https://lostplate.com/beijing-hutong-evening-food-tour/'),'p12161335':('Old Beijing Dinner Tour','北新桥地铁站附近','https://untourfoodtours.com/product/old-beijing-dinner/'),'p12720431':('Late Night Food Tour in the French Concession','淮海中路333号','')}
 for z in rows(c,1):
  if z['existing']!='-' and not z['key'] in tours:continue
  k=z['key']
  if k in tours:
   name,addr,website=tours[k]
   new[k]=dict(key=k,joint=k,name=z['name'],addr=addr,website=website,r=z['r'],v=z['v'],url=z['url'],date=z['date'],listpage=z['listpage'],kind='s',platform='t',source='Tripadvisor · activity',cat=['Food Tours'],lat=None,lon=None)
  if k=='t14131666':
   new[k]=dict(key=k,joint=k,name=z['name'],addr='',r=z['r'],v=z['v'],url=z['url'],date=z['date'],listpage=z['listpage'],kind='s',cat=['Paint and pottery studios'],lat=None,lon=None)
 path=Path(c+'.add.json')
 if path.exists():
  for x in json.loads(path.read_text()):new.setdefault(x['key'],x)
 path.write_text(json.dumps(list(new.values()),ensure_ascii=False,indent=1))
 print(c,len(new),'high-volume',len([z for z in new.values() if z['v']>=100]))
if __name__=='__main__':
 for c in ('bj','sh','sz'):additional(c)
