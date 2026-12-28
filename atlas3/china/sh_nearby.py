from decide import *
from urllib.parse import quote
from geo_lookup import writepins
def collect():
 j=json.load(open('desk/detail-sh.json'))
 shops={}
 known={q['key'] for z in pool('sh') for q in z['obs']}|{z['key'] for z in pool('sh')}|{y['key'] for _,y,_ in json.load(open('../pool/sh.out.json'))}
 add=json.load(open('sh.add.json'))
 known|={o['key'] for o in add}
 for z in j.values():
  for q in z.get('links',[]):
   k='c'+str(q['poiId'])
   if k in known or k in shops:continue
   if q['group']!='nearbyShop' or not float(q.get('score',0)) or not int(q.get('commentCount')):continue
   u=z['url']
   jnt={'c31972486':'t14159368','c84433135':'t33368286','c18176582':'w126633','c10568724':'t3363722','c71269909':'c10524092','c18176532':'t3362157','c62407085':'t3363360'}.get(k,k)
   shops[k]=dict(key=k,joint=jnt,kind='p',name=q['name'],native=q['name'],url=u+'#:~:text='+quote(q['name'],safe=''),listpage=u,date=z['date'],r=float(q['score']),v=int(q['commentCount']),lat=None,lon=None,addr='',cat=['Shopping'])
   print(k,jnt,q['name'],q['score'],q['commentCount'])
 if shops:
  add.extend(shops.values())
  Path('sh.add.json').write_text(json.dumps(add,ensure_ascii=False,indent=1))
if __name__=='__main__':collect()
