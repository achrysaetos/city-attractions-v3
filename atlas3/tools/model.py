"""Link the field notes to verified evidence. The address check and independent judgement come before this renderer."""
import sys,os,urllib.parse,hashlib,datetime,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.screen import *
from geography import wgsgcj,NATIVE
from station import closest
REGIONS={'sh':'Shanghai municipality','sz':'Shenzhen municipality','bj':'Beijing municipality','ty':'Tokyo Metropolis','os':'Osaka City','ky':'Kyoto City','tw':'Taipei City','hk':'Hong Kong SAR','sg':'Singapore'}
AREAS={'sh':'districts','sz':'districts','bj':'districts','ty':'wards and municipalities','ky':'wards','os':'wards','tw':'districts','sg':'planning areas','hk':'districts'}
CENTER={'sh':[31.226,121.475,11.4],'sz':[22.549,114.040,24.0],'bj':[39.925,116.395,19.2],'ty':[35.682,139.737,17.4],'ky':[35.003,135.764,11.6],'os':[34.679,135.493,10.8],'tw':[25.049,121.543,11.8],'hk':[22.304,114.166,15.0],'sg':[1.300,103.846,12.8]}
GRADES={'22':'Signature visit','21':'For enthusiasts','12':'Strong all-round visit'}
STUDY={'A':'A public walk with several distinct stops or things to notice. The area needs reviews of its own.','S':'An irreplaceable collection, view, practice or physical feature worth seeing in person.','F':'A precise branch and something distinctive to order. A stall and its building need separate support.','R':'Craft, curation, design or a specialist range that justifies visiting this address.','E':'A specific thing to do or attend, with repeatable access and a stable start point. The evidence must fit that activity.'}
def field(c,suffix,prefix='staging'):return root/prefix/f'{c}.{suffix}'
def urls(c,x,n,local):
 term=(local or n).replace(' · ',' ')+' '+(NATIVE[c] if c in cn and local else x['area']+' Taipei' if c=='tw'else names[c])
 point=f"{x['lat']:.6f},{x['lon']:.6f}"
 pp={'api':1,'query':point if x.get('pinnote')and c not in cn else term}
 if x.get('placeid')and pp['query']!=point:pp['query_place_id']=x['placeid']
 go='https://www.google.com/maps/search/?'+urllib.parse.urlencode(pp)
 if c in cn:
  y,z=wgsgcj(x['lat'],x['lon'])
  am=f"https://uri.amap.com/marker?position={z:.6f},{y:.6f}&name="+urllib.parse.quote(local or n)+'&coordinate=gaode&callnative=0'
 else:am=''
 return am or go,go
def normalized_count(o):
 s=str(o.get('printed')or'')
 return (s,True) if re.search(r'\d[KM]$',s,re.I)else(f"{o['v']:,}",False)
def record(o):
 shown,rounded=normalized_count(o)
 d=dict(key=o['key'],type=o['platform'],source=o['source'],rating=o['r'],reviews=o['v'],shown=shown,rounded=rounded,date=o['date'],listing=o['name'],url=o['url'],listpage=o.get('ratingpage') or o.get('listpage') or o['url'],batch=o['batch'])
 for old,new in [('updated','modified'),('ownerProof','operator'),('recheck','verified'),('rechecknote','statusnote'),('reopen','reopen')]:
  if o.get(old):d[new]=o[old]
 return d
def possible_minimum(o):
 shown,rd=normalized_count(o)
 if not rd:return o['v']
 fac=1000000 if shown.endswith('M')else 1000
 dp=len(shown.split('.')[1])-1 if '.' in shown else 0
 # Treat a trailing zero in rounded K values as the same 0.1K display precision as a neighboring decimal.
 if not dp and int(shown[:-1])<100:dp=1
 return max(1,round(o['v']-0.5*fac*10**(-dp)))
def stability(c,g,obs):
 loss=[];tick=[]
 for o in obs:
  if len(obs)>1 and not evaluate(c,g,[a for a in obs if o['key']!=a['key']])['band']:loss.append(o['key'])
  if not evaluate(c,g,[a if a['key']!=o['key']else dict(a,r=round(a['r']-.1,3))for a in obs])['band']:tick.append(o['key'])
 single=len(obs)==1
 filtered=[i for i in obs if i['v']>=100]
 tiny=not evaluate(c,g,filtered)['band']
 mix=max(o['r']for o in obs)-min(o['r']for o in obs)>=.39999999
 roundrisk=not evaluate(c,g,[dict(i,v=possible_minimum(i))for i in obs])['band']
 rough=not evaluate(c,g,[dict(i,r=i['r']-.05)for i in obs])['band']
 strict=evaluate(c,g,[dict(i,v=max(1,math.floor(i['v']*.8)))for i in obs])
 return dict(loss=loss,tick=tick,stable=not single and not loss,different=mix,tiny=tiny,roundrisk=roundrisk,tight=rough,smaller=not strict['band'])
def rating_parts(c,g,x):
 b=P['scales'][c];f=P['floor'][g];v=x['v'];a=x['adjusted']
 parts=[cap((a-f)/(4.90-f)),cap(math.log2(1+v/b)/6),10*min(1,x['agreement']/2)]
 assert abs(45*parts[0]+45*parts[1]+parts[2]-x['index'])<1e-6
 return parts
@lru_cache(None)
def stations(c):
 records=read(root/f'common/geo/{c}-stations.json')
 if c=='sh':
  # OSM labels vary by platform. Use one English name for each interchange.
  roman={'上海马戏城':'Shanghai Circus World','上海火车站':'Shanghai Railway Station','虹桥火车站':'Hongqiao Railway Station','世博大道':'Shibo Avenue','长江西路':'West Changjiang Road','金山北':'Jinshan North','上海赛车场':'Shanghai Circuit'}
  for s in records:
   if s[4] in roman:s[2]=roman[s[4]]
 if c=='ky':
  for s in records:
   service={'n6060517711':'Hankyu','n4095203265':'Randen'}.get(s[3])
   if service:s[2]+=' ('+service+')'
 return records
@lru_cache(None)
def stations_plus(c):return [s+[which_area(c,*s[:2])[0]]for s in stations(c)]
def rankone(c,x,manual):
 k,g,grade,title,native,tag,why,note,website=manual
 assert x['key']==k and g in CODES and grade in GRADES,manual
 assert title and tag and why and note,manual
 assert x.get('lat')and x.get('lon')and x['area'] and x['proof'],(c,k,'pin')
 assert x['g']==g and x['band'] and x['state']=='Review',(c,k,x['g'],g,x['reason'])
 test=evaluate(c,g,x['obs'])
 assert test['band'] and test['band']==x['band'] and abs(x['q']-test['q'])<1e-7 and x['v']==test['n'] and x['r']==test['r'],(c,k,'rules')
 assert website=='-' or website.startswith(('http://','https://')),(c,manual)
 native=''if native=='-'or native==title else native
 station=closest(stations(c),x)
 atlasid=c+'-'+k
 near={row[0]:row[1:] for row in tsv(field(c,'rail.tsv'))}
 if k in near:
  sel=[s for s in stations(c)if s[3]==near[k][0]]
  station=closest(sel,dict(x,key='override'),3000) if sel else None
  assert station or near[k][0]=='-',(c,k,near[k])
 proof=[record(o)for o in x['obs']];lead=proof[0];public,google=urls(c,x,title,native)
 core=dict(key=k,uid=atlasid,city=c,cityname=names[c],name=title,native=native,group=g,category=CATS[g],grade=grade,priority=GRADES[grade],tag=tag,why=why,note=note,site=website if website!='-'else'',map=public,google=google,area=x['area'],addr=x['addr'],lat=x['lat'],lon=x['lon'],pinnote=x['pinnote'],pinSource=x.get('proof')or'',station=station,aliases=x['alt'],score=x['index'],avg=x['q'],adj=x['adjusted'],reviews=x['v'],rating=x['r'],shown=lead['shown'],rounded=lead['rounded'],parts=rating_parts(c,g,x),proof=proof,bands=x['routes'],band=x['band'],m=x['agreement'],b=P['scales'][c],**stability(c,g,x['obs']))
 return core
def rankkey(t,w=45):return (t['grade']!='22',-round((90-w)*t['parts'][0]+w*t['parts'][1]+t['parts'][2],8),-t['reviews'],-t['avg'],t['key'])
def rankall(rows):
 rows.sort(key=rankkey)
 catcounts=defaultdict(int)
 for i,p in enumerate(sorted(rows,key=lambda t:rankkey(t)[1:]),1):
  p['evidenceRank']=i
 for i,p in enumerate(rows,1):
  p['rank']=i;catcounts[p['group']]+=1;p['cr']=catcounts[p['group']]
 for w in [20,45,70]:
  for i,x in enumerate(sorted(rows,key=lambda t:rankkey(t,w)),1):
   x.setdefault('positions',{})[str(w)]=i
   if w==45:assert x['rank']==i
 return rows
def plans(c,rows,mode):
 plans0=[];sel={p['key']:p for p in rows}
 if mode=='test':
  group=sorted(rows,key=lambda a:distance((a['lat'],a['lon']),CENTER[c][:2]))[:4]
  return [dict(ids=[x['key']for x in group],title='City centre trial',info='Layout test. Only the interface is under review.',length=2000)]
 for title,info,seq in tsv(field(c,'walks.tsv')):
  ids=seq.split()
  assert len(ids)>=2 and all(x in sel for x in ids) and len(ids)==len(set(ids)),(c,title,ids)
  coords=[(sel[k]['lat'],sel[k]['lon'])for k in ids]
  d=sum(distance(a,b) for a,b in zip(coords,coords[1:]))
  plans0.append(dict(ids=ids,title=title,info=info,length=round(d)))
 return plans0
def ranked(c,arr,picks,mode):
 look={x['key']:x for x in arr}
 rows=[]
 for row in picks:
  if row[0]not in look:raise Exception((c,row[0],'unknown',row[3]))
  rows.append(rankone(c,look[row[0]],row))
 assert len(rows)==len(set(p['key']for p in rows)),(c,'duplicate keys')
 assert len(rows)<=500,(c,'over the cap')
 rankall(rows)
 areas=Counter(p['area'] for p in rows)
 meta=dict(code=c,local=NATIVE[c],city=names[c],region=REGIONS[c],labels=AREAS[c],center=CENTER[c],areas=len(areas),size=len(rows),routes=plans(c,rows,mode),b=P['scales'][c],distribution=Counter(p['group']for p in rows),districts=areas)
 parts=defaultdict(list)
 if mode!='test':
  ids={p['key']for p in rows}
  for anchor,sub,part,local in tsv(field(c,'part.tsv')):
   assert anchor in ids and sub not in ids and (sub=='-'or sub in look),(c,anchor,sub)
   assert part and part not in {z[1]for z in parts[anchor]}
   parts[anchor].append([''if sub=='-'else sub,part,''if local=='-'else local])
 special={};starts={}
 if mode!='test':
  for k,label,url,reason in tsv(field(c,'access.tsv')):
   assert k in ids and k not in special and url.startswith('https://'),(c,k,url)
   special[k]=dict(label=label,link=url,note=reason)
  for k,descriptor,label,y,x,osm in tsv(field(c,'start.tsv')):
   assert k in ids and k not in starts and re.fullmatch('[nwr][0-9]+',osm),(c,k,osm)
   y=float(y);x=float(x)
   start=dict(lat=y,lon=x,pinnote='start',area=look[k]['area'])
   maps,_=urls(c,start,label,label)
   starts[k]=dict(what=descriptor,label=label,lat=y,lon=x,osm=osm,map=maps,source='https://www.openstreetmap.org/'+{'n':'node','w':'way','r':'relation'}[osm[0]]+'/'+osm[1:])
 for p in rows:
  p['walks']=[i for i,r in enumerate(meta['routes'])if p['key']in r['ids']]
  p['also']=parts[p['key']]
  if p['key']in special:p['access']=special[p['key']]
  if p['key']in starts:p['start']=starts[p['key']]
 if mode!='test':
  chosen={p['key']:p for p in rows}
  for key,extra,title,why in tsv(field(c,'activity.tsv')):
   v=look[extra]
   assert key in chosen and extra not in chosen and v['g']=='E' and v['state']=='Review' and v['band'] and why
   p=chosen[key]
   assert 'activity' not in p and distance((p['lat'],p['lon']),(v['lat'],v['lon']))<175
   p['activity']=dict(key=extra,title=title,note=why,links=[record(z)for z in v['obs']],path=v['band'])
 return dict(meta=meta,rows=rows)
def prototype(c):
 # Internal-only fixture. All dates, scores, source names and points reflect public records. Notes and grades are placeholders.
 arr=read(root/f'screen/{c}.json')
 picks=[]
 for g in CODES:
  ex=sorted([x for x in arr if x['state']=='Review'and x['g']==g],key=lambda x:-x['index'])
  for j,t in enumerate(ex[:23]):
   picks.append([t['key'],g,['22','12','21'][j%3],t['name'],t['native']or'-',t['tags'][0]if t['tags']else'Place','An internal typography sample for the city atlas. Test the balance of the information and the line spacing.','A second note for layout and search testing, including a leisurely walk by the river.','-'])
 obj=ranked(c,arr,picks,'test')
 write(root/f'drafts/{c}.json',obj)
 print(c,len(obj['rows']),obj['meta']['distribution'],flush=True)
if __name__=='__main__'and sys.argv[1:2]==['--prototype']:
 for c in sys.argv[2:]or names:prototype(c)

