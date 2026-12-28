"""Targeted public visitor information and access corrections kept outside guide books."""
from public import *
from urllib.parse import urljoin,urlsplit
def moreinfo(t):
 for x in t.xpath('//head//script|//script|//style|//noscript|//svg'):x.drop_tree()
 return dict(title=clean(' '.join(t.xpath('//title/text()'))),words=clean(' '.join(t.xpath('//body//text()')))[:16000],links=[(label,u) for label,u in links(t,'.') if u and not re.search(r'^(javascript|tel|mailto|#)',u)][:134])
def grab(request):
 paths={}
 avoid=set(Path('books/denied.txt').read_text().splitlines())
 for file in ('log/unavailable.tsv','independent/japan/unavailable.tsv'):
  for l in Path(file).read_text().splitlines():
   if re.search(r'\b(401|403|429|451)\b',l) and 'http' in l:avoid.add(urlsplit('http'+l.split('http',1)[-1]).hostname)
 for k,url in (r.split(' ',1)for r in request.strip().splitlines()if r.strip()):
  h=urlsplit(url).hostname
  if h in avoid or h.removeprefix('www.')in avoid:print('unavailable',h);continue
  assert k not in paths and re.fullmatch(r'[A-Za-z0-9_-]+',k)
  paths[k]=url
 f=Client(delay=5,allow=[urlsplit(v).hostname for v in paths.values()])
 for k,url in paths.items():
  path=Path('raw/visit')/(k+'.json')
  if path.exists():assert read(path)['url']==url
  d=f.get(url,path,moreinfo)
  if d:print(k,d['title'][:70],len(d['words']),flush=True)
if __name__=='__main__':grab(sys.stdin.read())
