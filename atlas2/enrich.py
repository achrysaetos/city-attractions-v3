from rank import *
from directory import *
def code_group(c):
 if c!='tw':return [c]+sorted(p.name for p in Path('raw/wl').glob(c+'-*') if p.is_dir())
 return ['tw','nt','tc','ks','tn','to','hc','hl','tt','ch','kl']+sorted(p.name for p in Path('raw/wl').glob('tw-*') if p.is_dir())
SKIP_RGX=r'hotel|lodging|hostel|parking|bus station|guest house|health clinic|auto repair|car dealer|car rental|taxi service|airport terminal|hostal|medical clinic|inn$|capsule|resort hotel|bed & breakfast|hair salon|dental|dentist|driving school|motel|serviced apartment|gynecologist|veterinarian|real estate|rental agency'
def skipcat(s):return bool(re.search(SKIP_RGX,s or '',re.I))
def dirfile(c,x):
 return Path(f"raw/top/{c}/poi/{x['id']}.json")
def dir_needed(c):
 groups=code_group(c)
 ids=set()
 for g in groups:
  for z in wl_rows(g):
   if z.get('placeId') and (z.get('numRatings') or 0)>0 and z.get('latitude'):ids.add(z.get('placeId'))
 cand=[]
 for x in dir_rows(c):
  if x.get('placeId') and x['placeId'] in ids:continue
  if not qualifies(x,c) or skipcat(x['category']):continue
  if dirfile(c,x).exists():continue
  x['city']=c
  cand.append(x)
 return sorted(cand,key=lambda x:-get_score(x))
def fetch_batch(f,c,sc,lim=9999):
 q=[a for a in dir_needed(c) if get_score(a)>=sc][:lim]
 print('begin',utc(),c,sc,len(q),flush=True)
 for i,x in enumerate(q):
  p=dirfile(c,x)
  if p.exists():continue
  obj=f.page(p,x['url'],dir_detail)
  if not obj:continue
  a=obj.get('record') or {}
  if not a.get('latitude') or not a.get('v') or a.get('closed'):
   print('inspect',c,x['id'],str(a.get('name'))[:32],a.get('latitude'),a.get('v'),a.get('closed'),flush=True)
  if i%10==0:
   print(utc(),c,i,len(q),f.n,(a.get('name') or '')[:28],a.get('r'),a.get('v'),flush=True)
def dir_plus(c):
 out=[]
 for x in dir_rows(c):
  p=dirfile(c,x)
  if not p.exists():continue
  obj=load(p);a=obj.get('record') or {}
  if not a.get('latitude') or not a.get('longitude'):continue
  if x.get('placeId') and a.get('placeId') and x['placeId']!=a['placeId']:continue
  loc=float(a['latitude']),float(a['longitude'])
  if c in CN:loc=gcjwgs(*loc)
  rate=a if a.get('v') and a.get('r') else x
  z=make(c,'d'+str(x['id']),a.get('name') or x['name'],rate['r'],rate['v'],loc,'Google · Top-Rated.Online',x['url'],x['catpage'],obj['accessed'][:10] if rate is a else x['date'],[x['category'] or a.get('kind') or ''],'d',addr=clean(a.get('address')),status='Directory listing',closed=bool(a.get('closed')),placeid=a.get('placeId') or x.get('placeId'),website=a.get('website'),printed=rate['printed'],updated=a.get('updated',''))
  if z:out.append(z)
 return out
if __name__=='__main__':
 f=Fetch(10.1)
 for arg in sys.argv[1:]:
  c,m,*lim=arg.split(':')
  if c=='report':
   for city in m.split(','):
    pool=dir_needed(city);done=dir_plus(city)
    print(city,len(done),'pending',len(pool),[(k,sum(get_score(i)>=k for i in pool)) for k in (6.0,6.3,6.5,6.7,6.9,7.1,7.3,7.5)])
  else:fetch_batch(f,c,float(m),int(lim[0]) if lim else 9999)
