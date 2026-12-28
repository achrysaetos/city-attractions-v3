"""Source checks on previously fetched public editorial pages with attributed review cards."""
from library import *
from lxml import html
pat=re.compile(r'katong|kampong|kampung|heritage|old-school|traditional|nostalgi|chinatown|street-food|chicken-rice|singapore-food|best-food|peranakan|laksa|nasi-lemak|kaya-toast|local-food|street-market|souvenir|little-india|joo-chiat|hawker|bookstore|old-shop|shop-local|authentic|durian|kueh|tanjong-pagar|tiong-bahru|local-brand|roti-prata|haji-lane|hawker-centre|orchard-road-guide|jalan-besar|geylang|bakeries|shop-sg|tea-house|dim-sum|flea-market|antique|retro|oldest|shopping-centre|fish-head|bak-kut|chilli-crab|coffee-shop|shophouse|bras-basah|neighbourhood-guide|kopitiam|food-guide|things-to-do-in',re.I)
def parse(doc,url,date,local):
 cards=[]
 for i,el in enumerate(doc.xpath('//*[@class="exp-card"]'),1):
  title=el.xpath('.//*[contains(concat(" ",normalize-space(@class)," ")," exp-title ")]')
  s=clean(' '.join(el.itertext()))
  q=re.search(r'\bGoogle Reviews\s+([1-5](?:[.][0-9])?)\s*\(([0-9,]+)\)',s)
  if not q or len(title)!=1:continue
  t=clean(title[0].text_content());v=int(q[2].replace(',',''));r=float(q[1])
  if v<=0:continue
  ad=re.search(r'\bContact Info Address (.+?)(?= Opening Hours| Contact Information| Google Reviews)',s)
  addr=clean(ad[1])if ad else''
  homes=[z for z in el.xpath('.//a/@href')if z.startswith('https://')and not any(p in z for p in ('/login','/api/','/auth','/private','/admin'))]
  cards.append(dict(title=t,r=r,v=v,address=addr,web=homes[0]if homes else'',url=url,date=date,local=local,card=i))
 return cards
def more(doc):
 return sorted(set(z.split('?')[0].split('#')[0]for z in doc.xpath('//a/@href')if z.startswith(('https://thesmartlocal.com/read/','https://eatbook.sg/')) and pat.search(z)and re.fullmatch('https://(?:thesmartlocal.com/read/|eatbook.sg/)[a-z0-9-]+/',z)))
def main():
 seen=set();cards=[];links=collections.Counter()
 for host in ['thesmartlocal.com','eatbook.sg']:
  for f in sorted((root/'islands/cache'/host).glob('*.gz')):
   m=read(f.with_suffix('.json'));url=m['url'];seen.add(url)
   a=gzip.open(f,'rt').read();doc=html.fromstring(a)
   if 'exp-card' in a:cards+=parse(doc,url,m['date'],str(f.relative_to(root)))
   links.update(more(doc))
 for x in (root/'books/sg/downloads').glob('*.html.gz'):
  a=gzip.open(x,'rt',errors='ignore').read()
  if 'thesmartlocal.com/read/' not in a and 'eatbook.sg/' not in a:continue
  doc=html.fromstring(a);links.update(more(doc))
  u=doc.xpath('//link[@rel="canonical"]/@href')
  if u:seen.add(u[0])
 save('legacy.tsv','title r v address web url date local card'.split(),[x.values()for x in cards])
 save('links.tsv',['url','number_of_source_pages'],[(u,v)for u,v in links.most_common()if u not in seen])
if __name__=='__main__':main()
