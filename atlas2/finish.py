from board import *
from station import *
from urllib.parse import urlencode,quote
CATEGORIES['F']='Restaurants & snacks'
REGIONS={'sh':'Shanghai municipality','sz':'Shenzhen municipality','bj':'Beijing municipality','ty':'Tokyo Metropolis','os':'Osaka city','ky':'Kyoto city','tw':'Taipei City','hk':'Hong Kong SAR','sg':'Singapore'}
AREAS={'sh':'districts','sz':'districts','bj':'districts','ty':'wards & municipalities','ky':'wards','os':'wards','tw':'districts','sg':'planning areas','hk':'districts'}
CENTER={'sh':[31.226,121.475,11.4],'sz':[22.549,114.040,24.0],'bj':[39.925,116.395,19.2],'ty':[35.682,139.737,17.4],'ky':[35.003,135.764,11.6],'os':[34.679,135.493,10.8],'tw':[25.049,121.543,11.8],'hk':[22.304,114.166,15.0],'sg':[1.300,103.846,12.8]}
SOURCES={'c':'Ctrip','t':'Tripadvisor','w':'Google via Wanderlog','d':'Google via Top-Rated.Online'}
def get_guide(c):
 out={}
 for l in manual(c,'guide'):
  k,cat,name,note,*local=l.split('|')
  if k in out:raise ValueError('Duplicate note '+k)
  assert cat in CATEGORIES and name and note, l
  out[k]=(cat,name,note,local[0] if local else None)
 return out
def get_picks(c):return ' '.join(manual(c,'picks')).split()
def get_routes(c):
 return [dict(title=title,ids=ids.split(),info=info) for title,ids,info in [s.split('|') for s in manual(c,'routes')]]
def google_link(c,x,name,local):
 term=(local or name).replace(' · ',' ')
 addr=x.get('addr') or ''
 if c in CN:term=term+' '+CN[c] if local else term+' '+CITIES[c]
 elif c=='tw':term+=' '+x['area']+' Taipei'
 else:term+=' '+CITIES[c]
 by_pin=bool(x.get('pin_note')) and c not in CN
 args=dict(api=1,query=f"{x['lat']:.6f},{x['lon']:.6f}" if by_pin else term)
 if x.get('placeid') and not by_pin:args['query_place_id']=x['placeid']
 return 'https://www.google.com/maps/search/?'+urlencode(args)
def amap_link(c,x,name,local):
 if c not in CN:return ''
 lat,lon=wgsgcj(x['lat'],x['lon'])
 return 'https://uri.amap.com/marker?position='+str(round(lon,6))+','+str(round(lat,6))+'&name='+quote(local or name)+'&coordinate=gaode&callnative=0'
def as_native(x,local,name):
 if local=='-':return ''
 s=clean(local or x.get('native'))
 if not s and re.search('[\u3400-\u9fff\u3040-\u30ff]',x['name']) and len(x['name'])<=64:s=x['name']
 if s==name:return ''
 return s
def extra_info(x,expected=None):
 g=x['primary'][0] if x.get('primary') else x['key'][0]
 approx=bool(g=='d' and re.search('[KM]$',x.get('printed') or ''))
 display=x['printed'] if approx else format(x['v'],',')
 return g,approx,display
def audit(c,d,x):
 pairs=[];seen=set()
 for k in x['evidence']:
  if k not in d:continue
  z=d[k]
  kind,approx,disp=extra_info(z)
  fam=kind if kind in 'ct' else 'g'
  if fam in seen:continue
  seen.add(fam)
  pairs.append(dict(key=k,listing=z['name'],type=kind,source=SOURCES[kind],rating=z['r'],reviews=z['v'],shown=disp,rounded=approx,url=z['url'],list=z['listpage'],date=z['date'],eligible=qualifies(z,c)))
  pairs[-1]['modified']=z.get('updated','') if kind=='d' else ''
 return pairs
def product(city,partial=False):
 d=all_rows(city)
 rr=candidates(city,d)
 gids=get_guide(city)
 from official import valid,meta
 allowed=set(' '.join(manual(city,'sites')).split())
 additional={i.split('|')[0]:i.split('|')[1] for i in manual(city,'urls')}
 sta=station_records(city)
 picks=get_picks(city);rts=get_routes(city)
 top=rr[:300]
 beyond=manual(city,'extra')
 if beyond:
  extras={x['key']:x for x in rr[300:]}
  top=top+[extras[k] for k in beyond if k in extras]
 keys=[z['key'] for z in top]
 if not partial:
  missing=set(keys)-gids.keys()
  assert not missing,(city,'missing note',missing)
  assert len(rr)>=300,(city,len(rr))
  assert len(picks)==len(set(picks)) and len(picks)>0 and not set(picks)-set(keys[:300]),(city,'picks',set(picks)-set(keys[:300]))
  assert all(k in keys for row in rts for k in row['ids']), (city,'itineraries',set(k for row in rts for k in row['ids'])-set(keys))
  assert not set(beyond)-set(keys[300:]),(city,beyond)
 out=[];cc=Counter()
 for i,x in enumerate(top):
  k=x['key'];cat,name,note,local=gids.get(k,('L',x['name'],'',None))
  local=as_native(x,local,name)
  cc[cat]+=1
  g,approx,disp=extra_info(x)
  proof=audit(city,d,x)
  primary=proof[0]
  assert primary['key']==x['primary']
  anchor=x.get('pinref')
  if not anchor:
   anchor=next((d[a]['url'] for a in x['evidence'] if d[a]['lat']==x['lat'] and d[a]['lon']==x['lon']),x['url'])
  q=dict(key=k,city=city,rank=i+1 if i<300 else 0,cr=cc[cat] if i<300 else 0,group=cat,category=CATEGORIES[cat],name=name,native=local,area=x['area'],note=note,pick=k in picks,
    rating=x['r'],reviews=x['v'],rounded=approx,shown=disp,score=round(get_score(x),9),source=SOURCES[g],origin=primary['listing'],url=x['url'],date=x['date'],collection=x['listpage'],addr=x.get('addr') or '',
    maps=google_link(city,x,name,local),amap=amap_link(city,x,name,local),lat=x['lat'],lon=x['lon'],station=closest(sta,x),anchor=anchor,pinnote=x.get('pin_note',''),sources=proof,placeid=x.get('placeid') or '')
  site=valid(x.get('website')) if k in allowed else None
  if site and meta(site).exists():
   record=load(meta(site))
   if record.get('status')=='200' and record.get('title'):q['site']=site
  if k in additional and valid(additional[k]):q['site']=additional[k]
  q['different']=any(z['reviews']>x['v'] and z['rating']<4.3 for z in proof[1:])
  q['support']=sum(z['eligible']for z in proof)
  out.append(q)
 metrics=dict(code=city,city=CITIES[city],local=NATIVE[city],region=REGIONS[city],labels=AREAS[city],center=CENTER[city],areas=len(set(x['area'] for x in out[:300])),total=len(d),pool=len(rr),minR=min(v['rating'] for v in out[:300]),minV=min(v['reviews'] for v in out[:300]),floor=RULES[city][1],rounded=sum(v['rounded'] for v in out[:300]),routes=rts,bySource=Counter(x['source'] for x in out[:300]),byCat=Counter(x['group'] for x in out[:300]),sens={w:len(set(keys[:300]) & {a['key'] for a in rated(rr,w)[:300]}) for w in (.1,.15,.25,.30)},extra=len(out[300:]))
 print(city,metrics['total'],len(rr),len(out),len(gids),metrics['areas'],metrics['minR'],metrics['minV'],metrics['byCat'],metrics['sens'],metrics['rounded'])
 dump(f'data/{city}_final.json',out)
 dump(f'data/{city}_meta.json',metrics)
 return out,metrics
if __name__=='__main__':
 for c in sys.argv[1:] or CITIES:product(c.rstrip('+'),partial=c.endswith('+'))
