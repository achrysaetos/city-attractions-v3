"""Reproduce physical listing evidence from archived public Chinese-language cards."""
from coverage import *
from urllib.parse import quote
keys=[('sh','c152870269','c154215212','R'),('bj','c76601','c10568579','R'),('sh','c10758356','c11168140','F')]
def records():
 for city,parent,key,category in keys:
  f=base.parent/f'atlas2/raw/ct/{city}/status/{parent}.json'
  d=read(f)
  match=[x for x in d['more']if 'c'+str(x['poiId'])==key]
  assert len(match)==1
  v=match[0];name=v['name']
  assert v['r']and v['v']and v['typ']==('SHOP'if category=='R'else'RESTAURANT'),v
  # Ctrip shopping links in these two archived cards lead to a generic zero ID.
  # Cite each of their parent pages, anchoring the card label to avoid any rating transfer.
  url=d['url']+'#:~:text='+quote(name) if category=='R'else v['url']
  obs=dict(key=key,name=name,native=name,r=v['r'],v=v['v'],url=url,listpage=d['url'],date=d['accessed'][:10],kind='p'if category=='R'else'r',cat=['Shopping'if category=='R'else'Dessert'],source='Ctrip',platform='c',lat=None,lon=None,addr='',joint=key)
  if key=='c154215212':
   _,lat,lon,label,*rr=next(row for row in read(base/'common/geo/sh-poi.json')if row[0]=='w264562378')
   assert label=='上海国际时尚中心'and rr[-1]=='retail'
   obs.update(addr='上海市杨浦区杨树浦路2866号',lat=lat,lon=lon)
  yield city,category,parent,f,obs
def save():
 rows=['city\tcategory\tkey\tvenue\tstars\tcount\trating_band_alone\tsource\tdate\tarchive\tparent_sight_key\tstatus']
 for city,category,parent,f,obs in records():
  key=obs['key'];result=evaluate(city,category,[obs])
  conclusion={'c154215212':'Recommend', 'c10568579':'Insufficient branch location and visitor evidence', 'c11168140':'Insufficient evidence for a dedicated visit to this branch'}[key]
  rows.append('\t'.join(map(str,[city,category,key,obs['name'],obs['r'],obs['v'],result['band'],obs['url'],obs['date'],f.relative_to(base.parent),parent,conclusion])))
  if key=='c154215212':(here/'sh.add.json').write_text(json.dumps([obs],ensure_ascii=False,indent=2)+'\n')
 (here/'ratings.tsv').write_text('\n'.join(rows)+'\n')
if __name__=='__main__':save()
