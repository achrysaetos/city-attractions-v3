"""One operator address from the archived candidate. Keep public menu and location evidence only."""
from sample import *
from urllib.parse import urlsplit,urljoin
from urllib.robotparser import RobotFileParser
from lxml import html
from datetime import datetime,timezone
import httpx,time
lookup='w441548'
site=candidates('sg')[lookup]['web']
host=urlsplit(site).hostname
assert site=='https://www.fatprincesg.com/'
def stamp():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def blocked():
 if any(host.removeprefix('www.') in ln for ln in (root/'books/denied.txt').read_text().splitlines()):return True
 checks=[root/'log/unavailable.tsv',root/'independent/japan/unavailable.tsv',*(root/'independent').glob('*/network.tsv'),*(root/'books').glob('*/log/requests.tsv'),Path('prince.tsv')]
 for f in checks:
  if f.is_file()and any('fatprincesg.com' in ln and re.search(r'\b(?:403|429|401|451|blocked|denied|CHALLENGE)\b',ln,re.I) for ln in f.read_text().splitlines()):return True
 for f in (root/'islands/cache'/host).glob('*.json'):
  if load(f).get('code') in [403,429,401,451]:return True
 return False
ua='AtlasReview/1.0 (public visitor information verification)'
def fetch(name,url):
 assert urlsplit(url).hostname==host and not blocked()
 target=Path(name+'.txt')
 if target.exists():return target.read_text()
 try:r=httpx.get(url,headers={'User-Agent':ua},timeout=16,follow_redirects=False)
 except httpx.RequestError as e:
  print(type(e).__name__);return
 status=str(r.status_code)
 if status=='200' and re.search(r'captcha|blocked|access denied|robot check|too many requests|just a moment',r.text[:600],re.I):status='CHALLENGE'
 with open('prince.tsv','a')as log:print(stamp(),url,status,sep='\t',file=log)
 print(url,status,flush=True)
 if status!='200':
  if status=='404' and name=='prince-robots':return ''
  return
 if name=='prince-robots':
  if not 'user-agent:' in r.text.lower() or '<html' in r.text.lower():return
  target.write_text(r.text);return r.text
 doc=html.fromstring(r.content)
 for a in doc.xpath('//script|//style|//iframe|//footer//form|//noscript'):a.drop_tree()
 body=' '.join(doc.text_content().split())
 href=list(dict.fromkeys(urljoin(url,a.get('href'))for a in doc.xpath('//a[@href]')if re.search(r'menu|food|dinner|about|contact|\.pdf',a.get('href'),re.I)))
 target.write_text(body+'\n'+'\n'.join(href))
 return target.read_text()
if __name__=='__main__':
 s=fetch('prince-robots',urljoin(site,'robots.txt'))
 if s is None:sys.exit()
 bot=RobotFileParser();bot.parse(s.splitlines())
 if all(bot.can_fetch(x,site) for x in (ua,'*','ChatGPT-User','GPTBot')):
  if not Path('prince.txt').exists():time.sleep(max(7,bot.crawl_delay(ua)or 0))
  body=fetch('prince',site)
  if body:print(body[:1900])
