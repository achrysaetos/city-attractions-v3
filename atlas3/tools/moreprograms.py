"""Confirm direct decimal on the program-page and count. Ignore coarser markup ratingValue."""
from tourlist import *
from urllib.parse import unquote
def records(c):
 q={}
 for f in sorted((root/'raw/viaguide').glob(c+'.*.json')):
  a=read(f)
  for k,x in a.get('items',{}).items():
   if not re.fullmatch('[A-Za-z0-9]+',k):raise ValueError(k)
   if k not in q:q[k]=dict(versions=set(),groups=[],pages=[],**x)
   z=q[k];z['groups'].append(f.stem.split('.')[1]);z['pages'].append(a['url'])
   if x['n']:z['versions'].add((x['r'],x['n']))
   if not z['n'] and x['n']:z.update(x)
 return q
def may(c,x):
 return any(evaluate(c,'E',[dict(r=r,v=n,key='x')])['band'] for r,n in x['versions'])
def live(t):
 title=clean(' '.join(t.xpath('//h1//text()')))
 s=clean(' '.join(t.xpath('//body//text()[not(ancestor::script or ancestor::style or ancestor::noscript or ancestor::svg)]')))
 geo=[]
 for a in t.xpath('//a[contains(@href,"maps.google") or contains(@href,"google.com/maps")]/@href'):
  z=unquote(a)
  if re.search('-?[0-9]{1,3}[.][0-9]+, *-?[0-9]{1,3}[.][0-9]+',z):geo.append(z[:240])
 meta=[]
 for a in t.xpath('//script[@type="application/ld+json"]'):
  try:x=json.loads(a.text.strip())
  except Exception:continue
  if isinstance(x,dict):x=x.get('@graph')or[x]
  for z in x:
   if not isinstance(z,dict)or 'aggregateRating'not in z:continue
   meta.extend([a for a in ('itinerary','location','touristType','tripOrigin') if a in z])
   origin=z.get('tripOrigin')or z.get('location')
   if isinstance(origin,dict) and origin.get('geo'):geo.append(origin['geo'])
 # Visible decimal next to reviews on this product. Test against displayed title and scale.
 pairs=[]
 for m in re.finditer(r'(?:^| )Reviews(?:\s+\([0-9,]+\))?\s+([0-5][.][0-9])(?=\b)',s,re.I):
  pairs.append(m[1])
 i=s.find(title)
 top=s[i+len(title):i+len(title)+175] if i>=0 and title else ''
 main=re.findall(r'\b([1-5][.][0-9])\s*\(?([0-9,]+)\)?(?: [Rr]eviews)?',top)
 b=correct(t)
 b.update(points=geo[:4],meta=meta,decimals=pairs[:3],top=top[:120],displays=main[:4])
 return b
def candidates(c,all_=False):
 return sorted(((k,q)for k,q in records(c).items()if all_ or may(c,q)or len(q['versions'])>1 and q['n']>=100),key=lambda z:(-(z[1]['n']or 0),z[0]))
def expand(tokens):
 for token in tokens:
  c,_,f=token.partition(':')
  for i,(k,x)in enumerate(candidates(c)):
   if not f or str(i)in f.split(',') or k in f.split(','):yield c,i,k,x
def scan(terms,fetch,details=False):
 cli=Client(10.4,allow=['www.viator.com'])
 for c,i,k,x in expand(terms):
  href=x['url'];p=Path('raw/activities/'+k+'.json')
  if fetch:
   data=cli.get(href,p,live)
   if cli.blocks:break
   print(c,i,k,x['versions'],data.get('name','')[:40],data.get('decimals'),data.get('displays'),len(data.get('points',[])),flush=True)
  elif details:
   if p.exists():
    data=read(p);s=data.get('frompage','')
    start=re.search(r'(?:Meeting point|Start point|Pickup point) (.+?)(?: End point| What To Expect| Start time| Itinerary|$)',s,re.I)
    auth=re.search(r'Supplied by (.+?)(?: Cancellation Policy|$)',s)
    print(c,i,k,data.get('name','')[:48],auth[1][:38]if auth else '?',str((start[1]if start else '-').split('Open in Google')[0])[:107],data.get('points',[])[:1],data.get('decimals'),data.get('displays'))
  else:print(c+str(i),x['n'],x['r'],href.split('/')[-2][:68],len(x['versions'])if len(x['versions'])>1 else '')
if __name__=='__main__':scan([x for x in sys.argv[1:]if not x.startswith('--')]or names,'--fetch'in sys.argv,'--details'in sys.argv)
