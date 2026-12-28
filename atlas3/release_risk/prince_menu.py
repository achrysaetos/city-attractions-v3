from prince import *
if __name__=='__main__':
 url=Path('prince.txt').read_text().splitlines()[1]
 assert url==site+'menu-middle-eastern-singapore'
 bot=RobotFileParser();bot.parse(Path('prince-robots.txt').read_text().splitlines())
 if all(bot.can_fetch(x,url) for x in (ua,'*','ChatGPT-User','GPTBot')):
  stamp0=datetime.fromisoformat(Path('prince.tsv').read_text().splitlines()[-1].split('\t')[0]).timestamp()
  wait=max(7,bot.crawl_delay(ua)or 0)+stamp0-time.time()
  if wait>0:time.sleep(wait)
  body=fetch('prince-menu',url)
  if body:print(body[:2300])
