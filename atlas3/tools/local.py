"""District-focused place discovery. Use publicly linked editorial index pages. Individual guest text is discarded."""
from public import *
from acquire import wander,select
from wl import wlparse
from itertools import chain
dest=Path('raw/ward')
base='https://wanderlog.com'
root2=Path('/workspace/atlas2/raw/wl')
WIDER={'tw':[146233,146234,2519,3728,3451],'sg':[650,4089], 'ty':[810,413,414,1086,1186,1249,907,555,406,1290,1329,1330,1362,1363,1484,1543,1864,1865,2258,2367,2785,3101,6771,1919,1521,1404,2124,1724,2771,2772,3807,4962,4964]}
focus='Neighborhoods|Street markets|Markets|Malls|Night markets|Shopping streets|Bookstores|Craft stores|Clothing stores|Shopping|Museums|Art galleries|Art museums|History museums|Art museums|Photography museums|Architectural buildings|Shows|Comedy clubs|Parks|Historic buildings|Arts and culture|Temples|Tourist attractions|Cultural attractions|Onsen|Hot springs|Hiking trails|Sweets|Public squares|Street food|Live music venues|Gardens|Fun attractions|Buildings|Shrines|Buddhist temples|Art galleries|Theme parks|Cafes|Coffee roasters|Traditional restaurants|Food to try|Flea markets|Ramen|Noodles|Bakeries|Breweries and beer|Cocktail bars|Markets|Historic sites|Specialty museums|Japanese sweets'.split('|')
focus=list(dict.fromkeys(focus))
def pick(t):
 links=list(dict.fromkeys(a.partition('?')[0]for a in t.xpath('//a/@href') if a.startswith('/list/geoCategory/')))
 data={}
 try:
  a=wander(t)['geoTripPlannerPage']['data'];geo=a.get('geo',{})
  data={k:geo[k]for k in ['name','countryName','latitude','longitude','regionName','id']if k in geo}
 except Exception:pass
 return dict(geo=data,guide=links[:140],title=clean(' '.join(t.xpath('//title/text()')))[:170])
def mapping():
 sites={}
 for f in ['ws0','ws1']:
  for l in Path('/workspace/research/debug/'+f).read_text().splitlines():
   m=re.fullmatch(r'https://wanderlog.com/tp/(\d+)/[a-z-]+-trip-planner',l)
   if m:sites[int(m[1])]=l
 return sites
def scan(cli):
 sites=mapping()
 for c in WIDER:
  for i in WIDER[c]:
   if i not in sites:continue
   info=cli.get(sites[i],dest/f'{c}_{i}.json',pick)
   if cli.blocks:return
   print(i,str(info.get('geo'))[:130],len(info.get('guide',[])),flush=True)
def known():
 return {p.stem for tag in ['ty*','tw','sg'] for d in root2.glob(tag) for p in d.glob('*.json')}
def possible():
 seen=known()
 extra=[]
 checks={i:read(pt) for c,ids in WIDER.items() for i in ids if (pt:=dest/f'{c}_{i}.json').exists()}
 for c,ids in WIDER.items():
  for rank,i in enumerate(ids):
   info=checks.get(i,{})
   geo=info.get('geo',{})
   if c=='tw'and geo.get('countryName')not in ('Taiwan','Taiwan (Province of China)'):continue
   if c=='ty'and geo.get('countryName')not in ('Japan',None):continue
   if c=='sg'and geo.get('countryName')not in ('Singapore',None):continue
   for url in info.get('guide',[]):
    ix=url.split('/')[3]
    if ix in seen:continue
    urlpart=url.lower()
    if 'attractions-in-'in urlpart or 'things-to-do-'in urlpart:
     extra.append((-1,rank,c,url,'Attractions',str(i)));break
    elif 'must-see' in urlpart or 'best-places-to-visit' in urlpart:
     extra.append((26,rank,c,url,'Notable places',str(i)))
 folders=sorted(root2.glob('ty-*'))
 for j,x in enumerate(folders):
  cats={}
  for p in x.glob('*.json'):cats.update(read(p).get('cats',{}))
  for k in focus:
   if k not in cats:continue
   u=cats[k]
   if u.split('/')[3]in seen:continue
   extra.append((focus.index(k),j,'ty',u,k,x.name))
 for f in dest.glob('??-*.json'):
  obj=read(f);z=obj.get('gid')
  if not z or int(z) not in checks or f.stem[:2]=='ty' and f.stem.split('-')[1]!=str(z):continue
  for tag in focus+['Attractions','Restaurants']:
   if tag not in obj['cats']:continue
   if f.stem[:2]=='ty'and tag not in ('Museums','Parks','Attractions','Neighborhoods','Art museums','Markets','Shows','Shrines','Hot springs','Shopping'):continue
   extra.append((-1 if tag in ['Attractions','Markets']else 1,0,f.stem[:2],obj['cats'][tag],tag,str(z)))
 out=[]
 for score,num,c,url,tag,key in sorted(extra):
  idx=url.split('/')[3]
  if idx in seen:continue
  assert idx.isdigit() and url.startswith('/list/geoCategory/')
  seen.add(idx)
  out.append([c,key,idx,tag,base+url])
 return out
def fetch(cli,cap):
 opts=possible();print('Primary plan',len(opts),Counter(r[3]for r in opts),flush=True)
 n=0
 for city,key,idx,tag,url in opts:
  target=dest/f'{city}-{key.replace("ty-","")}-{idx}.json'
  if target.exists():continue
  if n>=cap:break
  n+=1
  info=cli.get(url,target,wlparse)
  print(city,key,tag,info.get('geo'),len(info.get('rows',[])),flush=True)
  if cli.blocks:return
if __name__=='__main__':
 dest.mkdir(exist_ok=True)
 f=Client(5.8)
 if '--scan'in sys.argv:scan(f)
 if '--plan'in sys.argv:print(len(possible()),Counter(r[3]for r in possible()))
 if '--fetch'in sys.argv and not f.blocks:fetch(f,int(sys.argv[sys.argv.index('--fetch')+1]))

