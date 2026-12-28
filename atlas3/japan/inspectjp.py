from public import *
def txpage(u):
 t=tree(u)
 return ' '.join(' '.join(t.xpath('//body//text()[not(ancestor::script or ancestor::style or ancestor::noscript)]')).split())
def xlist(u,pat='.',n=22):
 t=tree(u)
 return list(dict.fromkeys((compact(x)[:62],urljoin(u,x.get('href'))) for x in t.xpath('//a[@href]') if re.search(pat,compact(x),re.I)))[:n]
def excerpts(u,pat,n=4,before=40,after=100):
 s=txpage(u); end=0;out=[]
 for m in re.finditer(pat,s,re.I):
  if m.start()<end:continue
  out.append(s[max(0,m.start()-before):m.end()+after]);end=m.end()+after
  if len(out)>=n:break
 return out
def brief(urls,pat,n=2):
 for u in urls:
  if paths(u)[1].exists():
   print(u,*excerpts(u,pat,n),sep=' · ')
  elif paths(u)[0].exists():print(u,json.loads(paths(u)[0].read_text()).get('error'))
