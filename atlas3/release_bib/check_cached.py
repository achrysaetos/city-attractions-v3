"""Internal control trace in existing review pages. No network access."""
import csv,json,gzip,re,unicodedata,subprocess
from pathlib import Path
from lxml import html
D=Path(__file__).resolve().parent
meta={p:json.loads(p.read_text())for p in (D.parent/'islands/cache').glob('*/*.json') if p.parent.name!='guide.michelin.com'}
names={}
def add(k,s):
 s=s.strip().lower()
 if len(s.encode())>=7:names[s]=k
for r in csv.DictReader((D/'data/Bib-review.csv').open(encoding='utf-8-sig')):
 if r['Original match']=='direct':continue
 k=r['Test ID']
 for x in (r['Entry'].split(' (')[0],r['Map name']if r['Map use']=='Venue name'else''):
  add(k,x)
for r in csv.DictReader((D/'data/Bib-context.csv').open(encoding='utf-8-sig')):
 if r['Use']=='Name or location lead':add(r['Test ID'],r['Source name'])
for r in csv.DictReader((D/'data/Bib-pairs.csv').open(encoding='utf-8-sig')):
 if r['Evidence role']!='Different outlet':add(r['Test ID'],r['Listing name'])
for k,name in {'hkM31':'劉森記麵家','hkM17':'好湯好麵','twM05':'大橋頭米糕','twM10':'雄記蔥抓餅','hkM60':'靠得住','twM26':'Songzhuyuan','sgM87':'Un Yang Kor Dai','sgM57':'MP Thai','hkM32':'Little Napoli'}.items():add(k,name)
# Batch quick lexical screen. Output only public names, source URLs and nearby numeric rating tokens.
for p,md in meta.items():
 if md['code']!=200 or not p.with_suffix('.gz').exists():continue
 try:b=gzip.open(p.with_suffix('.gz')).read().lower()
 except:continue
 if not any(t in b for t in (b'rating',b'review',b'google',b'openrice',b'tripadvisor')):continue
 selected=[(n,k)for n,k in names.items() if n.encode() in b]
 if not selected:continue
 try:doc=html.fromstring(b.decode('utf-8','ignore'));s=' '.join(' '.join(doc.xpath('//body//text()')).split())
 except:s=''
 for n,k in selected:
  ranges=[]
  for m in re.finditer(re.escape(n),s):
   segment=s[max(0,m.start()-300):m.end()+460]
   ratings=re.findall(r'([1-5][.．]\d\b|\d+[,0-9]*\s*[+多萬千]?\s*(?:ratings?|reviews?|則|個評|人評|評分|評論)|google\s*(?:review|rating|評)|openrice)',segment)
   ranges.extend(ratings)
  if ranges or p.parent.name in ('wanderlog.com','you.ctrip.com','www.tripadvisor.com','www.openrice.com','www.top-rated.online'):
   print(k,n,md['url'][:125],sorted(set(ranges))[:8],flush=True)
