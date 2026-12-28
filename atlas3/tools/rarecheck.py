from rare import *
def spot(t):
 a=clean(' '.join(t.xpath('//body//text()[not(ancestor::script or ancestor::style or ancestor::svg or ancestor::noscript)]')))
 for k,pat in caution.items():
  matches=set()
  for m in re.finditer(pat,a,re.I):
   key=m[0].casefold()
   if key not in matches:print(k,a[max(0,m.start()-44):m.end()+48],flush=True);matches.add(key)
 return {'done':True}
c=Client(8.5)
for path in sorted(Path('raw/verify').glob('*-check.json')):
 q=read(path)
 if not re.search(r'/place/(?:details|p)/[0-9]+(?:/|$)',q['url']):continue
 if '--directory' in sys.argv and 'top-rated.online' not in q['url']:continue
 if q['flags']and(not sys.argv[1:] or path.stem[:2]in sys.argv[1:]):
  print(path.stem,q['flags'],flush=True)
  c.get(q['url'],path.with_name(path.stem+'ed.json'),spot)
