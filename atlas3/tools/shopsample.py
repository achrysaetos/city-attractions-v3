from guide import *
from urllib.parse import urljoin
shop={'sh':C+'/cityguides/shanghai/shopping.htm','sz':C+'/cityguides/guangdong/shenzhen/shopping.htm','bj':C+'/cityguides/beijing/shopping.htm','ty':J+'e3053.html','ky':J+'e3958.html','os':J+'e4013.html','hk':'https://www.discoverhongkong.com/eng/shopping.html','tw':'https://www.travel.taipei/en/attraction/all/themed-shopping-areas?page=1','sg':'https://www.visitsingapore.com/see-do-singapore/shopping/'}
def parse(t):
 cards=[];hk=[];url=[]
 for z in t.xpath('//*[@aem-data]'):
  def labels(r):
   if type(r)==list:
    for k in r:labels(k)
   if type(r)==dict:
    o={k:v for k,v in r.items()if type(v)==str and re.fullmatch('cardTitle_t|pageUrl|ctaUrl|pillLabel_t|articleTitle_t|title_t|name_t|pageTitle|cardTitle|title|textTitle_t',k)and not re.search(r'image|dam/|logo',v,re.I)}
    if o:cards.append(o)
    for h in r.values():labels(h)
  try:labels(json.loads(z.get('aem-data')))
  except:pass
 for s in t.xpath('//script/text()'):
  if len(s)<12000:continue
  for k,v in re.findall('"([a-zA-Z_]{2,39})" *: *"([^"]{2,159})"',s):
   if k in('title','pageUrl','articleTitle','listingUrl','name','pageTitle','cardTitle') and not re.search('image|file|logo|thumbnail|/dam/|.jpg|.png',v,re.I):hk.append((k,v))
   if re.search('shop|experience|entertainment',v,re.I)and v.startswith(('https://www.visitsingapore.com/', '/'))and v not in url:url.append(v)
 doc=guide(t)
 titles=[]
 for e in t.xpath('//b|//strong|//h1|//h2|//h3|//h4|//th|//h5|//*[@class="title"]'):
  txt=clean(e.text_content())
  if 1<len(txt)<100:titles.append(txt)
 titles=[a for i,a in enumerate(titles)if i==0 or titles[i-1]!=a]
 return dict(**doc,titles=titles,cards=cards,linked=hk[:950],sgurl=url[:130])
def readpages(pages):
 f=Client(6.1)
 for c,u in pages.items():
  a=f.get(u,f'raw/public/{c}.retail.json',parse)
  print(c,a.get('title'),len(a.get('guide',[])),len(a.get('titles',[])),len(a.get('cards',[])),len(a.get('linked',[])),flush=True)
if __name__=='__main__':
 if '--fetch'in sys.argv:readpages(shop)
 else:
  for c in sys.argv[1:]:
   d=read(f'raw/public/{c}.retail.json');print(c,d['source'])
   print(' / '.join(d['titles'])[:1200])
   print(' / '.join(f"{i}.{t}"for i,(k,t,u)in enumerate(d['guide']) if k=='a')[:800])
