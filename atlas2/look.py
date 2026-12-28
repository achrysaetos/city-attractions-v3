import httpx,sys,lxml.html,re,os,hashlib,time
from pathlib import Path
def check(url,tag=""):
 path=Path("debug/verify-"+(tag or hashlib.md5(url.encode()).hexdigest()))
 if not path.exists():
  try:
   r=httpx.get(url,follow_redirects=True,timeout=13)
   if r.status_code!=200:print(url,r.status_code);return ''
   path.write_text(r.text);time.sleep(.7)
  except Exception as e:print(e);return ''
 soup=lxml.html.fromstring(path.read_text())
 for n in soup.xpath("//script|//style|//noscript|//svg"):n.drop_tree()
 return " ".join(' '.join(soup.itertext()).split())
if __name__=='__main__':
 from rank import all_rows
 d=all_rows(sys.argv[1])
 for k in sys.argv[2:]:
  url=d[k].get('website') if k in d else k
  if not url:print(k,'NO');continue
  s=check(url)
  print(k,s[:650])
