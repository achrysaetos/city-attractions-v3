from govguide import *
def area():
 for i in [31,30,29,28,27]:
  k='tw:20:'+str(i);a=loadurl(argurl(k))
  for j,(n,v)in enumerate(a['links']):
   if re.search(r'm1.aspx\?sno=0002(09|1\d)\d{1,2}$',v):yield k+':'+str(j)
def enhanced(u):
 rowfile=row(u).with_suffix('.extra')
 if rowfile.exists():return json.loads(rowfile.read_text())
 try:
  res=httpx.get(u,follow_redirects=True,timeout=16)
  print(res.status_code,u,flush=True)
  if res.status_code!=200:return {}
  t=lxml.html.fromstring(res.content.decode('utf-8','replace'))
  sp={}
  for a in t.xpath('//a[contains(@href,"&id=")]'):
   h=urljoin(str(res.url),a.get('href')).split('#')[0]
   if 'sNo=00021' not in h and 'sNo=00020' not in h:continue
   names='|'.join(s.strip()for s in [a.get('title',''),*a.xpath('.//img/@alt'),*a.xpath('.//img/@title')]if s.strip())
   if not names:names=' '.join(' '.join(a.getparent().itertext()).split())[:69]
   sp[h]=names[:115]
  rowfile.write_text(json.dumps(sp,ensure_ascii=False))
  return sp
 except Exception as e:print(e)
 return {}
if __name__=='__main__':
 for k in area():
  u=argurl(k);a=loadurl(u)
  if sys.argv[1]=='get':
   if not a:loadurl(u,True);time.sleep(5.6)
   if not row(u).with_suffix('.extra').exists():enhanced(u);time.sleep(5.6)
  elif a:
   if not row(u).with_suffix('.extra').exists():print(k,a.get('title','')[:21]);continue
   sp=enhanced(u)
   for i,(n,h)in enumerate(a['links']):
    if h in sp:print(k+':'+str(i),sp[h].split('|')[0][:55])
  else:print(k,u)
