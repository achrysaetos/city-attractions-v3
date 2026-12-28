from prince import *
from subprocess import run
if __name__=='__main__':
 links=[v for v in Path('prince-menu.txt').read_text().splitlines()if v.endswith('.pdf')]
 url=links[2]
 assert urlsplit(url).hostname==host and url.startswith(site+'_files/ugd/') and not blocked()
 bot=RobotFileParser();bot.parse(Path('prince-robots.txt').read_text().splitlines())
 target=Path('prince-lunch.txt')
 if not target.is_file()and all(bot.can_fetch(x,url) for x in (ua,'*','ChatGPT-User','GPTBot')):
  stamp0=datetime.fromisoformat(Path('prince.tsv').read_text().splitlines()[-1].split('\t')[0]).timestamp()
  wait=max(7,bot.crawl_delay(ua)or 0)+stamp0-time.time()
  if wait>0:time.sleep(wait)
  r=httpx.get(url,headers={'User-Agent':ua,'Accept':'application/pdf'},timeout=20,follow_redirects=False)
  with open('prince.tsv','a')as log:print(stamp(),url,r.status_code,sep='\t',file=log)
  if r.status_code==200 and r.content.startswith(b'%PDF'):
   q=run(['pdftotext','-layout','-','-'],input=r.content,capture_output=True,check=True)
   target.write_bytes(q.stdout)
 if target.exists():print(target.read_text()[:2400])
