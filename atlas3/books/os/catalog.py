from get import *
from functools import lru_cache
def string(el):
 return clean(' '.join(el.itertext()))
def title(el):
 s=string(el)
 if not s:
  s=el.get('aria-label')or el.get('title')or next(iter(el.xpath('.//img/@alt')),'')
 return clean(s)
def normalized(parent,u):
 u=urldefrag(urljoin(parent,(u or '').strip()))[0]
 if not u.startswith('https:')or len(u)>379 or re.search('javascript:|mailto:|\\.\\w{2,4}(?:png|gif|pdf|jpg)|\\.(?:png|gif|pdf|jpe?g|webp|zip|mp4|xls|docx?)($|\\?)',u,re.I):return ''
 s=urlsplit(u)
 if s.username or s.password or '@'in u:return ''
 return U.urlunsplit((s.scheme,s.netloc,s.path or '/',U.urlencode([(x,y)for x,y in U.parse_qsl(s.query)if not re.match('^utm|^fbclid|^lang$|^referrer',x,re.I)]),''))
def registry():
 return {t[1]:t for t in history()if t[4]=='ok'}
def links(p,local=True):
 row=registry()[p];base=row[3];res={}
 for a in read(p).xpath('//a[@href]'):
  href=a.get('href')
  if not href or href[0]=='#':continue
  u=normalized(base,href)
  if not u or u==base or local and hostname(u)!=hostname(base):continue
  value=title(a)
  if u not in res or len(res[u])<7 and len(value)>=7:res[u]=value[:125]
 return res
def catalog():
 dest=home/'work/links.tsv'
 past=rows(dest);known={r[-1]for r in past};visited=set(r[2]for r in past)
 for code,t in registry().items():
  if code in visited:continue
  for u,n in links(code).items():
   if u in known:continue
   past.append([str(len(past)+1),t[2],code,n.replace('|','-'),u]);known.add(u)
 save(dest,past)
 return past
def options():
 return {v[0]:v for v in rows('work/links.tsv')}
def ids(spec):
 tokens=spec.split()if type(spec)==str else spec
 out=[]
 for z in tokens:
  for t in z.split(','):
   if not t:continue
   if '-'in t:
    x,y=map(int,t.split('-'));out.extend(str(i)for i in range(x,y+1))
   else:out.append(t)
 return list(dict.fromkeys(out))
def make(file,spec):
 m=options()
 save(file,[[m[i][1],i,m[i][-1]]for i in ids(spec)])
 print(file,len(ids(spec)))
def browse(pub='',pat='.',maxlen=60,code='',after=0,before=999999,showurl=False):
 src=set(pub.split())
 for i,k,p,n,u in rows('work/links.tsv'):
  if int(i)<=after or int(i)>before or src and k not in src or code and p not in code.split() or not re.search(pat,n+' '+unquote(u),re.I):continue
  label=(n or unquote(urlsplit(u).path))[:maxlen]
  line=label if not showurl else label+' '+unquote(urlsplit(u).path)[-74:]
  print(i,line)
if __name__=='__main__':
 z=catalog()
 cnt=Counter(r[1]for r in z)
 print(len(z),'links',dict(cnt))
