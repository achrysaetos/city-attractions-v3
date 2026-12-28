from pathlib import Path
from urllib.parse import urlsplit,urljoin
import json,re,sys,gzip
from lxml import html
from collections import Counter
guide=Path('../../guides')
src=[(r[1],r[3],guide/'downloads'/(r[1]+'.html.gz'))for r in [s.split('\t')for s in (guide/'log/requests.tsv').read_text().splitlines()]if r[4]=='ok']
src.extend((r[1],r[2],guide/'future'/(r[1]+'.gz'))for r in [s.split('\t')for s in (guide/'future/received.tsv').read_text().splitlines()] if r[3]=='200')
def search(pat,urls=False,exclude='smartshanghai|tripadvisor|ctrip|trip.com|bing.com|qunar|wanderlog|top-rated|michelin',w=84):
 p=re.compile(pat,re.I)
 for k,u,t in src:
  h=urlsplit(u).hostname
  if re.search(exclude,h,re.I)or not t.exists():continue
  try:q=gzip.open(t,'rt').read()
  except:continue
  if not p.search(q):continue
  a=html.fromstring(q)
  if urls:
   seen=set()
   for l in a.xpath('//a[@href]'):
    v=urljoin(u,l.get('href'));name=' '.join(' '.join(l.itertext()).split())[:80]
    if v in seen or not p.search(v+' '+name):continue
    if re.search(exclude,v,re.I):continue
    seen.add(v)
    print(k,name,v[:149])
  else:
   for x in a.xpath('//script|//style|//noscript'):x.drop_tree()
   s=' '.join(' '.join(a.itertext()).split())
   hits=list(p.finditer(s))
   if hits:print(k,h,' | '.join(dict.fromkeys(s[max(0,m.start()-w//2):m.end()+w] for m in hits[:2])))
def pages(keys,pat,span=220):
 for k,u,t in src:
  if k not in keys.split():continue
  q=gzip.open(t,'rt').read();a=html.fromstring(q)
  print(k,u)
  print('Date',a.xpath('//meta[contains(@property,"time")]/@content')[:4],a.xpath('//time/@datetime')[:3])
  for x in a.xpath('//script|//style|//noscript'):x.drop_tree()
  s=' '.join(' '.join(a.itertext()).split())
  for m in list(re.finditer(pat,s,re.I))[:3]:print(s[max(0,m.start()-60):m.end()+span])
if __name__=='__main__':exec(sys.argv[1])
