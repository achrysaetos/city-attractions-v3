from public import *
from urllib.parse import quote,unquote
def named(t):
 a=t.xpath('//*[@id="mw-content-text"]')or t.xpath('//body')
 if not a:return {}
 b=a[0];markers=[];test=[];guides=[]
 for span in b.xpath('//*[@data-lat and @data-long] | //*[@data-lat and @data-lon]'):
  if len(test)<3:test.append([span.tag,span.get('class'),list(span.attrib)])
  tag=span.get('data-type')or span.get('data-group')
  name=span.get('data-name')or span.get('data-title')
  parent=span.xpath('ancestor-or-self::*[contains(@class,"vcard") or contains(@class,"listing")][1]')
  q=parent[0]if parent else span
  nam=q.xpath('.//*[contains(@class,"listing-name")]')
  if nam:name=clean(nam[0].text_content())
  if not name:continue
  try:lat=float(span.get('data-lat'));lon=float(span.get('data-long')or span.get('data-lon'))
  except:continue
  item=span.get('data-wikidata')or q.get('data-wikidata')or''
  markers.append([clean(name),tag,lat,lon,item])
 if not markers:
  for key in ['vcard','listing-name','listing','listing-map','marker']:
   q=b.xpath('//*[contains(@class,"'+key+'")]')
   if q:test.append([key,len(q),q[0].get('class'),list(q[0].attrib)])
 for x in b.xpath('.//a[@href]'):
  u=x.get('href').split('#')[0]
  if u.startswith(('/wiki/','./'))and not re.search(r'Category:|Template:|File:|Special:|Talk:|User:',u):
   title=unquote(u.split('/wiki/')[-1].removeprefix('./'))
   if '/'in title and title not in guides:guides.append(title)
 return dict(title=clean(t.xpath('//title')[0].text_content()),markers=markers,links=guides,structure=test)
def start(codes):
 f=Client(4.8)
 for c in codes:
  u='https://en.wikivoyage.org/wiki/'+names[c].replace(' ','_')
  d=f.get(u,Path('raw/public')/(c+'.json'),named)
  if not d:continue
  print(c,len(d['markers']),d['markers'][:2],d['links'][:3],d['structure'][:1],flush=True)
  if f.blocks:return
if __name__=='__main__':start(list(names))
