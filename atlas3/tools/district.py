from quality import *
import math
import json
# New local directories and the unrated variant of citywide guides are evaluated separately from earlier extracts.
def files(c):
 return [root/'raw/neighborhood'/f'{c}.json']+sorted((root/'raw/ward').glob(c+'-*.json'))
def trans(c,d,r):
 if not (r.get('rating') and r.get('numRatings')):return
 if not 0<r['rating']<=5:return
 xy=r.get('latitude'),r.get('longitude')
 if xy[0] and xy[1]and c in cn:
  from geography import gcjwgs
  xy=gcjwgs(*xy)
 status=r.get('businessStatus')
 path=r.get('path','')or''
 u='https://wanderlog.com'+path if path.startswith('/place/details/')else d['source']
 k='w'+str(r['id'])
 return dict(name=r['name'],key=k,r=r['rating'],v=r['numRatings'],cat=r.get('categories') or [],addr=clean(r.get('address')),url=u,listpage=d['source'],ratingpage=d['source'],date=d['accessed'][:10],status=status or '',closed=bool(r.get('permanentlyClosed')or 'CLOSED'in(status or'')),placeid=r.get('placeId'),ta=r.get('tripadvisorLocationId'),website=r.get('website'),lat=xy[0],lon=xy[1],kind='w',via=d.get('geo'),platform='g',source='Google via Wanderlog',joint=k)
def obtain(c):
 files0=files(c)
 fresh={};ns=Counter()
 for f in files0:
  d=read(f)
  for r in d['rows']:
   ns['cards']+=1
   a=trans(c,d,r)
   if not a:continue
   ns['rated']+=1
   key=a['key']
   if key in fresh and (not not a['lat'],a['v'],a['date'])<=(not not fresh[key]['lat'],fresh[key]['v'],fresh[key]['date']):continue
   fresh[key]=a
 return fresh,ns
def assemble(c,emit=False):
 fresh,ns=obtain(c)
 a,e,index=load(c);old=read(root/'archive'/f'{c}.json')['records']
 known={q['key']:q for q in old+read(root/f'new/{c}.add.json')+(read(teamfile(c,'add.json'))if teamfile(c,'add.json').exists()else[])}
 pids={q['placeid']:q['key']for q in known.values()if q.get('placeid')}
 save=root/'new'/f'{c}.amend.json'
 previous=read(save)if save.exists()else []
 extra=[q for q in previous if not q.get('district')]
 keep=[];pending=[];conf=[];promising=[];same=[]
 traces=Counter()
 nearest=defaultdict(list)
 names_db=defaultdict(list)
 for z in a:
  if 'w' in z['key']and z['key']in fresh and z['key']not in known:continue
  if z['lat']:nearest[(round(z['lat']*225),round(z['lon']*200))].append(z)
  for key in list(set(map(norm,z['alt']))):
   if len(key)>4:names_db[key].append(z)
 for k,o in fresh.items():
  if k in known:
   other=known[k]
   if other.get('placeid')and o.get('placeid')and o['placeid']!=other['placeid']:conf.append([k,'id',o['name'],other['name'],o['placeid'],other['placeid']])
   if o.get('closed')and not other.get('closed'):conf.append([k,'was open',o['name'],other['name'],o['r'],o['v']])
   if o.get('v')!=other.get('v')or o.get('r')!=other.get('r'):
    comp=index.get(k,{})
    same.append([k,other['r'],other['v'],o['r'],o['v'],other.get('name'),o['name'],comp.get('key'),comp.get('g'),o['listpage']])
   if other.get('lat')or not o.get('lat'):traces['already covered']+=1;continue
   o['joint']=index[k]['key']if k in index else k
  elif o.get('placeid') in pids:
   pid=pids[o['placeid']]
   if pid.startswith('w'):traces['same google']+=1;continue
   o['joint']=index[pid]['key']if pid in index else pid
  o['district']=True
  keep.append(o)
  if o['closed']:traces['closed']+=1;continue
  lat,lon=o.get('lat'),o.get('lon')
  if not lat or not lon:traces['no pin']+=1;continue
  neighborhood,gap=which_area(c,lat,lon)
  if gap>(0 if c=='tw'else 500):traces['outside']+=1;continue
  traces['inside']+=1
  x,y=round(lat*225),round(lon*200)
  titled=norm(o['name'])
  cats=types([o])
  passers=''.join(g for g in CODES if evaluate(c,g,[o])['band'])
  visit=[k,cats,passers,o['name'],neighborhood,o['r'],o['v'],o['addr'][:75],o['url'],o['website']]
  if passers:promising.append(visit)
  context={v['key']:v for i in range(x-1,x+2)for j in range(y-1,y+2) for v in nearest[i,j]}
  for z in names_db[titled]:context[z['key']]=z
  tag='t'+str(o.get('ta'))
  if tag in index and o.get('ta'):context[index[tag]['key']]=index[tag]
  for t,z in context.items():
   if k==t or any(u['key']==k for u in z['obs']):continue
   dist=pin_distance2(o,z)if z.get('lat') else -1
   pt=any(u['key']==tag for u in z['obs'])
   if not pt and dist>560 and titled not in {norm(t)for t in z['alt']}:continue
   sim=max([cmp(q,o['name'])for q in z['alt']]+[0])
   if pt or sim>=82 or 0<=dist<=68 and sim>=49 or (0<=dist<10 and o['v']>=120)or sim>61 and 0<=dist<220:
    if sim<48 and not pt and not z['band']and not passers:continue
    brief=[k,o['name'],o['r'],o['v'],cats,neighborhood,passers,z['key'],z['name'],z['g'],z['r'],z['v'],sim,dist,yn2(pt)]
    if z['state']=='Review' or passers or pt and z['v']>=100:pending.append(brief)
  if o['joint']!=k:traces['linked to Google']+=1
 def fmt(s,lines):
  savefile(root/f'checks/{c}.ward{s}.tsv',lines)
 fmt('promising',sorted(promising,key=lambda x:(x[1],-x[6])));fmt('risk',conf);fmt('older',same)
 fmt('pairs',sorted(pending,key=lambda x:(x[0],-x[12],x[13])))
 keys={q['key']for q in keep}
 joins={k:v for k,v in tsv(root/f'checks/{c}.wardjoin.tsv')}
 skip={k:note for k,note in tsv(root/f'checks/{c}.wardomit.tsv')}
 for q in keep:
  if q['key']in joins:q['joint']=joins[q['key']]
 write(root/f'checks/{c}.ward.json',keep)
 if emit:
  assert all(k in keys for k in joins)
  assert all(k in keys for k in skip)
  final=[q for q in keep if q['key']not in skip]
  assert not any(o.get('district')and o['key']not in keys for o in previous)
  write(save,extra+final)
 print(c,len(files(c)),ns,'unique',len(fresh),'changes',len(same),len(conf),'fresh',len(keep),len(promising),'plausible',len(pending),'pairs',traces,flush=True)
def pin_distance2(o,z):return round(distance([o['lat'],o['lon']],[z['lat'],z['lon']]))
def yn2(h):return 'TA ID'if h else ''
if __name__=='__main__':
 for c in [k for k in sys.argv[1:]if k in names]or names:assemble(c,'--publish'in sys.argv)

