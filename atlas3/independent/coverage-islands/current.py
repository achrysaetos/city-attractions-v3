"""Targeted public landing pages for location checks. Store only title, visit facts and ordinary public links."""
from library import *
from lxml import html
import httpx,time,datetime
from urllib.parse import urlsplit,urljoin
sites={
 'alley':'https://www.alleybar.sg/',
 'durian':'https://durianbb.com.sg/',
 'wanglai':'https://cnygoodies.com.sg/',
 'moc':'https://www.moc.gov.tw/'
}
def avoid():
 denied=set((root/'books/denied.txt').read_text().splitlines())
 for p in [root/'log/unavailable.tsv',root/'independent/japan/unavailable.tsv',base/'network.tsv',*(root/'books').glob('*/log/requests.tsv')]:
  for row in tsv(p):
   if any(v in ('403','429','401','451','blocked','denied')for v in row):
    for link in row:
     if link.startswith('http'):denied.add(urlsplit(link).hostname)
 for host in set(urlsplit(z).hostname for z in sites.values()):
  for p in (root/'islands/cache'/host).glob('*.json'):
   if read(p).get('code') in [403,429,401,451]:denied.add(host)
 return set(h.removeprefix('www.')for h in denied if h)
def run(which):
 denied=avoid();cool={};errors=collections.Counter()
 with httpx.Client(follow_redirects=False,timeout=16)as session:
  for key in which:
   url=sites[key];host=urlsplit(url).hostname;path=base/(key+'.json')
   assert url.startswith('https://') and re.fullmatch('[a-zA-Z0-9_-]+',key)and not re.search('login|oauth|api/|reservation|/cart/|/admin',url)
   if path.exists():assert read(path)['url']==url;continue
   if host.removeprefix('www.') in denied or errors[host]>=2:print('unavailable',host);continue
   if cool.get(host,0)>time.monotonic():time.sleep(cool[host]-time.monotonic())
   try:r=session.get(url)
   except httpx.RequestError as e:
    print(key,type(e).__name__,str(e)[:82])
    if not re.search(r'\b403\b',str(e)):return
    denied.add(host.removeprefix('www.'))
    with (base/'network.tsv').open('a')as log:print(datetime.datetime.now(datetime.timezone.utc).date().isoformat(),403,url,0,sep='\t',file=log)
    continue
   cool[host]=time.monotonic()+6.5
   status=str(r.status_code);date=datetime.datetime.now(datetime.timezone.utc).date().isoformat();title='';n=0
   if status=='200' and 'text/html' in r.headers.get('content-type',''):
    doc=html.fromstring(r.text);title=clean(' '.join(doc.xpath('//title/text()')))[:140]
    if re.search('just a moment|are you human|access denied|please verify|captcha|403 forbidden|security check|denied',title,re.I):status='blocked'
    else:
     for x in doc.xpath('//script|//style|//svg|//noscript|//form|//input|//textarea|//iframe|//*[@id="comments"]'):x.drop_tree()
     links=list(dict.fromkeys((clean(el.text_content())[:80],urljoin(url,el.get('href').split('#')[0])) for el in doc.xpath('//a[@href]') if el.get('href') and not re.search('^javascript|^tel:|mailto:|^#|login|oauth|logout|admin|api/|/cart|checkout|register',el.get('href'),re.I)))
     s=clean(' '.join(doc.xpath('//body//text()')))[:14000];n=len(s)
     path.write_text(json.dumps(dict(date=date,url=url,title=title,words=s,links=links[:300]),ensure_ascii=False))
   if status in ['403','429','401','451','blocked']:denied.add(host.removeprefix('www.'))
   if status.startswith('5'):errors[host]+=1
   print(date,status,key,title[:74],n,r.headers.get('Location','')[:78],flush=True)
   with (base/'network.tsv').open('a')as log:print(date,status,url,n,sep='\t',file=log)
if __name__=='__main__':run(sys.argv[1:] or sites)
