"""Supplemental Taipei challenge. Use only published restaurant card fields.
iFoodie scores are compared as local interest, never inserted into the admission formula.
"""
from twfood import *
AREAS='大安區 中山區 中正區 松山區 士林區 大同區 萬華區 內湖區 北投區 文山區 南港區 台北市信義區'.split()
FOOD='小吃 火鍋 精緻高級 甜點 早午餐 酒吧 冰品飲料 飲料店 合菜 牛肉麵 咖啡 素食 早餐 古早味 市場美食 夜市美食'.split()
places='迪化街 西門町 天母 大稻埕 永康街 民生社區 士林夜市'.split()
def parse(t):
 title=clean(' '.join(t.xpath('//title/text()')))[:135]
 rows=[]
 for data in t.xpath('//script[@type="application/ld+json"]/text()'):
  try:
   x=json.loads(data)
   if x.get('@type')=='CollectionPage':
    me=x.get('mainEntity',{})
    ls=me.get('itemListElement')or[]
    if ls:
     for r in ls:
      entity=r.get('item')or r
      if not isinstance(entity,dict):continue
      q={k:entity.get(k)for k in ('name','address','geo','url','aggregateRating','servesCuisine')if entity.get(k)}
      if q:rows.append(q)
  except Exception:continue
 if not rows:
  print('None or no LD available',flush=True)
 for z in t.xpath('//article[contains(@class,"restaurant-item")]'):
  link=z.xpath('.//a[contains(@href,"/restaurant/")]/@href')
  if not link:continue
  key=link[0].split('/restaurant/')[1].split('-')[0]
  part=z.xpath('.//*[contains(@class,"review-row")]')
  if not part:continue
  match=re.search(r'([0-5][.][0-9]|5|4|3|2|1)\s*([0-9,]+)\s*則評論',clean(' '.join(part[0].itertext())))
  for row in rows:
   if '/restaurant/'+key in (row.get('url')or '')and match:
    row['contextStars']=float(match.group(1));row['contextCount']=int(match.group(2).replace(',',''))
 return dict(title=title,entries=rows)
def run(options):
 c=Client(7,allow={'ifoodie.tw'})
 for query in options:
  path='raw/local/food-'+query+'.json'
  obj=c.get(host+'best/台北市/'+query,path,parse)
  if obj:print(query,len(obj['entries']),obj['title'][:33],flush=True)
  if c.blocks:return
if __name__=='__main__':run(sys.argv[1:] or AREAS+FOOD+places)
