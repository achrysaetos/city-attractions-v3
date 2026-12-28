"""Prepare independent article collections. No use of existing rankings in discovery."""
import json,pathlib,shutil,time,hashlib,re,os
from urllib.parse import urlsplit
from collections import Counter
P=pathlib.Path(__file__).resolve().parent
old=P.parent/'guides'
deny=set('www.timeout.com www.tripadvisor.com english.shanghai.gov.cn guide.michelin.com you.ctrip.com www.dianping.com www.qunar.com www.mafengwo.cn en.wikivoyage.org www.trip.com www.openrice.com www.viator.com wanderlog.com www.top-rated.online tabelog.com www.openrice.com www.yelp.com'.split())
for f in (old/'log/requests.tsv',old/'future/received.tsv'):
 if f.exists():
  for line in f.read_text().splitlines():
   items=line.split('\t')
   if any(s in ('401','403','429','451','blocked')for s in items):deny.update(urlsplit(u).hostname for u in items if u.startswith('https://'))
cache={}
for f in list((P.parent/'islands/cache').rglob('*.json'))+list((P.parent/'japan/public').glob('*.meta')):
 try:d=json.loads(f.read_text())
 except:continue
 v=d.get('status')or d.get('code');u=d.get('url')or''
 if not u:continue
 if v in [401,403,429,451]or d.get('blocked')or '403' in d.get('error',''):deny.add(urlsplit(u).hostname)
 pf=f.with_suffix('.gz'if f.suffix=='.json'else'.html.gz')
 if v==200 and pf.is_file():cache[u]=str(pf)
deny.discard(None)
(P/'denied.txt').write_text('\n'.join(sorted(deny))+'\n')
(P/'cache.json').write_text(json.dumps(cache,ensure_ascii=False))
(P/'hosts').mkdir(exist_ok=True)
print('restricted',len(deny),'cache',len(cache))
cities={'ty':('japan','tokyo'),'ky':('japan','kyoto'),'os':('japan','osaka'),'sz':('china','shenzhen'),'bj':('china','beijing'),'tw':('taiwan','taipei'),'hk':('china','hong-kong'),'sg':('singapore','singapore')}
for code,(country,city) in cities.items():
 path=P/code
 for sub in ['log','downloads','work','curate','ledger']: (path/sub).mkdir(exist_ok=True,parents=True)
 for name in 'get.py register.py catalog.py outline.py extract.py inspect_sources.py'.split():
  text=(old/name).read_text()
  if name=='get.py':
   text=text.replace("last=defaultdict(float)","block |= set((home.parent/'denied.txt').read_text().split())\n last=defaultdict(float)")
   text=text.replace('def fetch(files,cooldown=False):','''import fcntl
def permit(h):
 state=home.parent/'hosts'/re.sub(r'[^a-z0-9.-]','_',h.lower())
 f=state.open('a+');fcntl.flock(f,fcntl.LOCK_EX)
 f.seek(0);s=f.read().strip()
 if s=='stop':f.close();return
 delay=(float(s) if s else 0)-time.time()
 if delay>0:time.sleep(delay)
 return f
def release(f,status):
 f.seek(0);f.truncate(0)
 f.write('stop' if status in ('401','403','429','451','blocked')else str(time.time()+10));f.close()
def fetch(files,cooldown=False):''')
   text=text.replace('   at=now()','''   guard=permit(h)
   if not guard:block.add(h);continue
   at=now()''').replace("   if s in ('403'","   release(guard,s)\n   if s in ('403'")
   text=text.replace("    if u in seen or stored(u).exists():continue","    if u in seen or stored(u).exists():continue\n    assert urlsplit(u).scheme=='https' and urlsplit(u).hostname and not re.search(r'/((private|api|login|signup|register|account|admin|users|search|auth|purchase|billing)(/|$))',urlsplit(u).path,re.I),u")
  if name=='register.py':
   text=text.replace("('start.tsv','extra.tsv','third.tsv','more.tsv')","('start.tsv','extra.tsv','third.tsv','more.tsv','publishers.tsv')")
  (path/name).write_text(text)
 hubs=[
 ('CU','Culture Trip','Travel editorial',f'https://theculturetrip.com/asia/{country}/'+(city if city!=country else'')),
 ('AF','AFAR','Travel editorial',f'https://www.afar.com/travel-guides/{country}/{city}/guide'if code not in ['hk','sg']else f'https://www.afar.com/travel-guides/{city}/guide'),
 ('RO','Rough Guides','Travel editorial',f'https://www.roughguides.com/{country}/'+(city+'/' if country!=city else'')),
 ('FO','Fodor’s','Travel editorial',f'https://www.fodors.com/world/asia/{country}'+('/'+city if country!=city else'')),
 ('FR','Frommer’s','Travel editorial',f'https://www.frommers.com/destinations/{city}/'),
 ('WD','World Travel Guide','Travel editorial',f'https://www.worldtravelguide.net/guides/asia/{country}/'+(city+'/' if country!=city else'')),
 ('GT','The Guardian','Travel editorial',f'https://www.theguardian.com/travel/{city}')]
 if code in ['sz','bj','hk']:
  hubs+=[('TI','Travel China Guide','Tour operator guide','https://www.travelchinaguide.com/attraction/'+{'sz':'guangdong/shenzhen/','bj':'beijing/','hk':'hongkong/'}[code]),('CD','China Discovery','Tour operator guide','https://www.chinadiscovery.com/'+city+'/'+city+'-attractions.html')]
 if code in ['ty','ky','os']:
  hubs+=[('JP','Japan Guide','Travel editorial','https://www.japan-guide.com/e/e'+{'ty':'2164','ky':'2158','os':'2157'}[code]+'.html'),('IT','Inside '+city.title(),'Local editorial','https://www.inside'+city+'.com/'),('MA','MATCHA','Travel editorial','https://matcha-jp.com/en/'+city)]
  hubs+=[('TX','Tokyo Weekender','Local editorial','https://www.tokyoweekender.com/')] if code=='ty'else[]
 if code=='tw':hubs+=[('TR','Taipei Travel','Destination authority','https://www.travel.taipei/en'),('TB','Taiwan Obsessed','Local editorial','https://www.taiwanobsessed.com/taipei-travel-guide/')]
 if code=='hk':hubs+=[('DH','Hong Kong Tourism Board','Destination authority','https://www.discoverhongkong.com/eng/explore.html'),('SS','Sassy Hong Kong','Local editorial','https://www.sassyhongkong.com/')]
 if code=='sg':hubs+=[('HS','Honeycombers','Local editorial','https://thehoneycombers.com/singapore/'),('TS','TheSmartLocal','Local editorial','https://thesmartlocal.com/read/'),('VS','Visit Singapore','Destination authority','https://www.visitsingapore.com/neighbourhood/featured-neighbourhood/'),('EB','Eatbook','Food specialist','https://eatbook.sg/')]
 w=path/'start.tsv'
 if not w.exists():w.write_text(''.join('\t'.join(r)+'\n'for r in hubs))
 print(code,len(hubs),[urlsplit(u).hostname for *_,u in hubs if urlsplit(u).hostname in deny])

