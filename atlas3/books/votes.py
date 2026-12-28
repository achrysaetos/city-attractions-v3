"""Inspect separately attributed review widgets on public HTML already collected.
The editorial mentions are locked independently before digital comparison.
Deduplicate at venue and platform level. Never combine multiple Google embeds.
"""
from combine import *
import gzip
from lxml import html
def clean(z):return ' '.join(z.split())
def cards(b):
 articles={v['localPageKey']:k for k,v in b.guides.items()}
 pairs=[]
 for day,key,pub,url,state,*zz in rows(b.home/'log/requests.tsv'):
  if state!='ok' or not url.startswith('https://thesmartlocal.com/'):continue
  src=articles.get(key,'')
  body=gzip.open(b.home/'downloads'/(key+'.html.gz'),'rt',encoding='utf-8').read()
  if 'Google Reviews'not in body:continue
  doc=html.fromstring(body)
  for i,el in enumerate(doc.xpath('//*[@class="exp-card"]'),1):
   title=el.xpath('.//span[contains(@class,"exp-title ")]')
   s=clean(' '.join(el.itertext()))
   q=re.search(r'\bGoogle Reviews\s+([1-5](?:[.][0-9])?)\s*\(([0-9,]+)\)',s)
   if not q or len(title)!=1:continue
   t=clean(title[0].text_content())
   v=int(q[2].replace(',',''));r=float(q[1])
   if v<=0:continue
   ad=re.search(r'\bContact Info Address (.+?)(?= Opening Hours| Contact Information| Google Reviews)',s)
   addr=clean(ad[1])if ad else''
   links=[z for z in el.xpath('.//a/@href')if z.startswith('https://')and not any(p in z for p in ('/login','/api/','/auth','/private','/admin'))]
   pairs.append(dict(title=t,r=r,v=v,address=addr,web=links[0]if links else'',url=url,date=day,src=src,key=key,card=i))
 return pairs
def gaps(b,rs):
 idx={norm(v):k for k,x in b.pool.items()for v in [x['name'],x.get('native')]+x['alt']if v}
 for i,o in enumerate(rs,1):
  if norm(o['title'])in idx:continue
  if (o['r']>=4.3 and o['v']>=650 or o['r']>=4.5 and o['v']>=290):print(i,o['src'],o['title'][:58],o['r'],o['v'],o['address'][:36])
if __name__=='__main__':
 for c in sys.argv[1:]:
  b=Book(c)
  rs=cards(b);print(c,'cards',len(rs),'total with guides',sum(x['src']in b.real for x in rs))
  if rs:
   writecsv(b.path/'widgets.csv',rs);gaps(b,rs)
