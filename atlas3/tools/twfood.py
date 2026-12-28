"""Paired public visitor numbers and independent dining leads from local Taiwanese-language guides."""
from public import *
from urllib.parse import quote,unquote
import hashlib
host='https://ifoodie.tw/'
def card(t):
 title=clean(' '.join(t.xpath('//title/text()')))[:135]
 f=links(t,'review|^/restaurant|^/place|^/guide|^/explore|best/|^/search|^/post|^/district|台北市|^/city|^/food|category')
 nav=[(a[:60],b) for a,b in f if b.startswith(('/',host)) and len(b)<370]
 # Inspect for publisher-provided aggregate review fields and visible establishment cards.
 jsonld=[]
 for raw in t.xpath('//script[@type="application/ld+json"]/text()'):
  try:
   data=json.loads(raw)
   for x in (data if isinstance(data,list)else [data]):
    if not isinstance(x,dict):continue
    jsonld.append([x.get('@type'),list(x),str(x.get('aggregateRating')or'')[:96]])
  except Exception as e:pass
 page=clean(' '.join(t.xpath('//body//text()[not(ancestor::script|ancestor::noscript|ancestor::style)]')))
 rating_elements=[(z.tag,z.get('class','')[:100],clean(z.text_content())[:27],z.get('aria-label',''))for z in t.xpath('//*[contains(@class,"rating") or contains(@class,"Rating") or contains(@class,"star-")]')if len(z.text_content())<80]
 ml=[(a.get('href'),clean(a.text_content())[:26])for a in t.xpath('//a[@href]')if a.get('href').startswith(('/restaurant/','/place/'))]
 pubs=[(s.get('id'),len(s.text),s.text[:74])for s in t.xpath('//script')if s.text and len(s.text)>1000 and 'application/ld+json'not in str(s.get('type'))]
 return dict(title=title,nav=nav[:160],ld=jsonld[:9],scoremarks=rating_elements[:6],first=page[:1180],places=ml[:50],pubs=pubs[:4])
def test(k):
 url=urljoin(host,k)
 dest='raw/local/tw-'+hashlib.sha1(url.encode()).hexdigest()[:9]+'.json'
 data=cli.get(url,dest,card)
 if data: print(dest,data['title'],data['first'][97:283],len(data['nav']),data['nav'][:3],data['ld'][:2],data['scoremarks'][:3],data['pubs'][:1],flush=True)
if __name__=='__main__':
 cli=Client(6.9,allow={'ifoodie.tw'})
 for path in sys.argv[1:]:test(path)

