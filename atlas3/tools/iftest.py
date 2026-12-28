"""Local dining challenge for Taipei. Treat public blogger counts as suggestive only.
Review each unique listing that has at least 50 reports on any of the 35 guide pages.
Keep exact name and address. Never infer identity from transliteration or distance alone.
"""
from ifguide import *
import math
def shortlist():
 out={}
 for word in AREAS+FOOD+places:
  p=Path('raw/local/food-'+word+'.json')
  if not p.is_file():continue
  o=read(p)
  for v in o['entries']:
   k=v['url'].split('/restaurant/')[-1].split('-')[0]
   if not re.fullmatch('[a-f0-9]{24}',k):print(k);continue
   y=out.setdefault(k,dict(key=k,primary=v['name'],address=v.get('address',{}).get('streetAddress',''),link=v['url'],pages=[],high=0))
   y['pages'].append(dict(query=word,link=o['url'],date=o['accessed'][:10],r=v.get('contextStars'),n=v.get('contextCount')))
   y['high']=max(y['high'],v.get('contextCount',0))
 return list(out.values())
def geo(t):
 for q in t.xpath('//script[@type="application/ld+json"]/text()'):
  try:
   obj=json.loads(q)
   if not isinstance(obj,dict):continue
   if obj.get('@type')=='Restaurant':
    return {'geo':obj.get('geo'),'addr':obj.get('address',{}).get('streetAddress',''),'name':obj.get('name',''),'score':obj.get('aggregateRating')}
  except:pass
 return dict(title=clean(' '.join(t.xpath('//title/text()')))[:80])
def run(fetch=False):
 arr=shortlist();write('checks/local-all.json',arr)
 selected=[i for i in arr if i['high']>=50 or re.search(r'人和園|鼎泰豐|阿城鵝肉|賣麵炎仔|熊記|一甲子',i['primary'])]
 print(len(arr),len(selected),flush=True)
 client=Client(9,allow={'ifoodie.tw'})
 for a in sorted(selected,key=lambda x:(not('人和園'in x['primary']),-x['high'])):
  dest=Path('raw/local/place-'+a['key']+'.json')
  x=client.get(a['link'],dest,geo)if fetch else read(dest)if dest.is_file()else{}
  u=x.get('geo')or{}
  print(a['primary'],a['address'],u.get('latitude'),u.get('longitude'),flush=True)
  if client.blocks:break
if __name__=='__main__':run('--fetch'in sys.argv)
