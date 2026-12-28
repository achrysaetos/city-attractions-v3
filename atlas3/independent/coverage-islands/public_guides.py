"""Check a focused set of already linked read-only public guides for venue-level Google review widgets."""
from cards import *
import httpx,time,datetime
from urllib.parse import urlsplit
targets=[
 'https://thesmartlocal.com/read/joo-chiat-katong-guide/',
 'https://eatbook.sg/best-chicken-rice-singapore/',
 'https://thesmartlocal.com/read/best-hawker-centres/',
 'https://eatbook.sg/oldest-restaurants-singapore/',
 'https://thesmartlocal.com/read/singapore-food-brands/',
 'https://eatbook.sg/best-singapore-food/',
 'https://thesmartlocal.com/read/geylang-singapore-then-and-now/',
 'https://eatbook.sg/cheap-peranakan-food/'
]
def run(urls):
 linked={s[0] for s in tsv(base/'links.tsv')}
 for path in base.glob('sg-*.json'):
  linked.update(read(path).get('links',[]))
 denied=set((root/'books/denied.txt').read_text().splitlines())
 for p in [root/'log/unavailable.tsv',root/'independent/japan/unavailable.tsv',base/'network.tsv']:
  for row in tsv(p):
   if any(v in ('403','429','401','451','blocked')for v in row):
    for link in row:
     if link.startswith('http'):denied.add(urlsplit(link).hostname)
 cooldown={};outages=collections.Counter()
 with httpx.Client(follow_redirects=False,timeout=17)as f:
  for u in urls:
   host=urlsplit(u).hostname
   assert host in ('thesmartlocal.com','eatbook.sg') and u in linked
   slug=urlsplit(u).path.strip('/').split('/')[-1]
   path=base/f'sg-{slug}.json'
   if host in denied or path.is_file() or outages[host]>=2:continue
   if cooldown.get(host,0)>time.monotonic():time.sleep(cooldown[host]-time.monotonic())
   try:r=f.get(u)
   except httpx.RequestError as e:print(type(e).__name__,str(e)[:120]);return
   cooldown[host]=time.monotonic()+6.5
   date=datetime.datetime.now(datetime.timezone.utc).date().isoformat()
   status=str(r.status_code);title='';pairs=[]
   if status=='200' and 'text/html' in r.headers.get('content-type',''):
    t=html.fromstring(r.text)
    title=clean(' '.join(t.xpath('//title/text()')))[:140]
    if re.search('just a moment|are you human|access denied|please verify|captcha|403 forbidden|security check',title,re.I):status='blocked'
    else:
     pairs=parse(t,u,date,path.name)
     path.write_text(json.dumps(dict(date=date,url=u,title=title,cards=pairs,links=more(t)),ensure_ascii=False))
   if status in ['403','429','401','451','blocked']:denied.add(host)
   if status.startswith('5'):outages[host]+=1
   print(date,status,u,len(pairs),flush=True)
   with (base/'network.tsv').open('a')as f2:print(date,status,u,len(pairs),sep='\t',file=f2)
if __name__=='__main__':run(targets)
