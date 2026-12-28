from pathlib import Path
from urllib.parse import urlsplit,urljoin
import sys,re,time,httpx,lxml.html,json
from datetime import datetime,timezone
root=Path('agents/hksg/official')
root.mkdir(exist_ok=True)
def get(label,url):
 cache=root/(label+'.json')
 if cache.exists():
  a=json.loads(cache.read_text())
  assert a['url']==url
  return a
 a={'url':url,'status':'','at':datetime.now(timezone.utc).isoformat(timespec='seconds')}
 try:
  with httpx.stream("GET",url,timeout=16,follow_redirects=True)as r:
   a.update(status=r.status_code,link=str(r.url))
   if r.status_code==200:
    b=bytearray()
    for part in r.iter_bytes(65536):
     b.extend(part)
     if len(b)>3000000:break
    tree=lxml.html.fromstring(bytes(b),parser=lxml.html.HTMLParser(encoding='utf-8'))
    for el in tree.xpath('//script|//style|//noscript|//iframe|//svg|//template'):el.drop_tree()
    a['title']=' '.join(tree.xpath('string(//title)').split())
    a['links']=[]
    if '.xml'in url:a['links']=[['sitemap',k] for k in re.findall(r'<loc>(?:<!\[CDATA\[)?(https?://[^<\]]*)',b.decode('utf-8','replace'))]
    for el in tree.xpath('//a[@href]'):
     l=urljoin(str(r.url),el.get('href'))
     t=' '.join(' '.join(el.itertext()).split())[:96]
     if len(l)>350 or not l.startswith('https://')or [t,l]in a['links']:continue
     a['links'].append([t,l])
    a['text']=' '.join(' '.join(tree.itertext()).split())[:89000]
 except Exception as e:a['status']=type(e).__name__
 cache.write_text(json.dumps(a,ensure_ascii=False))
 return a
def go(f):
 last={}
 remaining=[x.split(' ',1) for x in Path(f).read_text().splitlines() if x and not x.startswith('#')]
 while remaining:
  valid=[x for x in remaining if time.time()>=last.get(urlsplit(x[1]).netloc,0)]
  if not valid:
   time.sleep(max(.1,min(last[urlsplit(u).netloc]for _,u in remaining)-time.time()))
   continue
  k,u=valid[0];remaining.remove([k,u])
  if not(root/(k+'.json')).exists():
   a=get(k,u)
   print(k,a['status'],a.get('title','')[:86],len(a.get('text','')),flush=True)
   last[urlsplit(u).netloc]=time.time()+13
   time.sleep(2)
def load(k):return json.loads((root/(k+'.json')).read_text())
if __name__=='__main__':go(sys.argv[1])

