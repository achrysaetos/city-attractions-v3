"""Write narrow program-led evidence following the shared protocol, with admission and mixed products separated."""
from __future__ import annotations
import csv,hashlib,json,re,math
from pathlib import Path
from coordinates import distance,gcjwgs
from readcity import allrecords
fields=next(csv.reader(Path('new.tsv').open(),delimiter='\t'))
policy=json.loads(Path('../common/policy.json').read_text())
platform={'kl':'Klook','kk':'KKday','gy':'GetYourGuide'}
def get_pair(code,d):
 s=d['schema'][0]
 assert str(s['sku'])==code[2:] and code[2:]in d['url']
 assert 'Product'in s['@type'] and d['category']=='detail'
 ar=s['rating']
 assert int(ar['bestRating'])==5
 n=ar['reviewCount'];r=ar['ratingValue']
 assert type(n) is int and 1<=r<=5 and n>0
 visr=visv=''
 if code[:2]=='gy':
  first=d['scores'][0]
  m=re.search(r'([0-5](?:[.][0-9])?)\s+([0-9,]+) reviews',first)
  assert m and int(m[2].replace(',',''))==n
  visr=float(m[1]);visv=n
  assert abs(visr-r)<.050001
  note='Detail count agrees with schema. Displayed stars in r, unrounded precision in schema_r.'
  r=visr
 else:
  assert ar['worstRating']==1
  note='Exact rating and count preserved together from the dedicated product schema.'
  if code[:2]=='kl':
   m=re.search(r'([0-5](?:[.][0-9])?)\s*/\s*5\s*([0-9,.K]+)(?:則評價| reviews)',d['scores'][0])
   if not m:
    m=next((k for t in d.get('visitor_facts',[])if (k:=re.search(r'([0-5][.][0-9])\s*[(]\s*([0-9,.K]+)則評價',t))),None)
   assert m,code
   visr=float(m[1]);visv=m[2].replace(',','')
   if 'K'in visv:note+=' Page abbreviates the count as '+visv+'.'
   elif int(visv)!=n or visr!=r:note+=' Display differs at '+str(visr)+' from '+visv+'. Diagnostic only.'
   else:note='Detail page display and 1–5 product schema agree.'
 assert d['url'].startswith('https://www.'+platform[code[:2]].lower()+'.com/')
 return dict(source=platform[code[:2]],source_id=s['sku'],r=r,v=n,scale='out of 5' if code[:2]=='gy' else '1–5',date=d['date'],url=d['url'],source_name=s['name'],schema_r=ar['ratingValue'],display_r=visr,display_v=visv,pair_check=note)

def band(obs,city,group='E'):
 assert len({o['source']for o in obs})==len(obs)
 lead=max(obs,key=lambda o:o['v'])
 weight=sum(math.sqrt(o['v'])for o in obs)
 q=sum(o['r']*math.sqrt(o['v'])for o in obs)/weight
 assert not any(o['v']>=100 and (o['r']<3.5 or (o['v']>=lead['v']/4 and o['r']<3.9))for o in obs)
 for name,(n,x,y,z)in policy['bands'][group].items():
  if name=='Agreement' and sum(1 for o in obs if o['v']>=100 and o['r']>=policy['agreement'][group])<2:continue
  if lead['v']>=max(n,x*policy['scales'][city]) and lead['r']>=y and q>=z:
   assert min(lead['r'],lead['schema_r'])>=y
   assert sum(min(o['r'],o['schema_r'])*math.sqrt(o['v'])for o in obs)/weight>=z
   return name,format(q,'.9f')
 return '',''

class Register:
 def __init__(self,c):
  self.city=c;self.rows=[];self.data={};self.locale={}
  self.pin={q[0]:q for q in json.loads(Path('../common/geo/'+c+'-poi.json').read_text())}
  self.entry={q[0]:q for q in json.loads(Path('../checks/'+c+'.entry.json').read_text())}
  self.universe={v['key']:{k:v[k]for k in ['name','native','proof','lat','lon']}for v in json.loads(Path('../candidate/'+c+'.json').read_text())}
  for u,d in allrecords(c).items():
   if d['category']!='detail':continue
   sid=str(d['schema'][0]['sku'])
   code=('gy' if 'getyourguide' in u else 'kl'if 'klook' in u else 'kk')+sid
   if code in self.data:
    prev=self.data[code]
    assert d['schema'][0]['rating']==prev['schema'][0]['rating'],code
    assert code in ['kl190642','kl9']
    selected=('/zh-HK/'in u if code=='kl9'else '.com/activity/' in u)
    self.locale[u]=d
    if not selected:continue
   self.data[code]=d
 def make(self,codes,op,names,kind,regret,identity,area,addr,pin,pintype,gate,word,story,access,comparison,caveat,context='',notes=None,visit=None):
  names=names.split(' | '); codes=codes.split()
  assert kind in ['program','corroboration','alternative','diagnostic']
  for key in re.findall(r'\b(?:[twdcp][0-9]{3,}|v[0-9]+P[0-9]+)\b',identity):
   assert key in self.universe,key
  z=self.pin.get(pin) or self.entry.get(pin)
  if pin in self.data:
   p=self.data[pin];ss=p['schema'][0]
   co=ss.get('geo')or next((q for q in p.get('card_data',[]) if 'latitude'in q and 'longitude'in q),None)
   assert co and self.city in ['ky','ty','os','sg','hk']
   z=[pin,round(float(co['latitude']),7),round(float(co['longitude']),7),ss.get('address',{}).get('streetAddress','').strip()or names[1]]
  if z is None:
   existing=self.universe[pin]
   assert existing['lat'] and existing['lon'] and existing['proof'].startswith('https://')
   z=[pin,existing['lat'],existing['lon'],existing['native']or existing['name']]
  pt=z[1:3];label=z[3] or ('Exit '+z[6])
  target='https://www.openstreetmap.org/'+('way/' if pin.startswith('w')else 'node/')+pin[1:]
  if pin in self.data:target=self.data[pin]['url']
  if pin in self.universe and pin not in self.pin and pin not in self.entry:target=self.universe[pin]['proof']
  rail=''
  if gate:
   g=self.entry[gate]
   rail=gate+' '+(g[3] or g[-1] or g[4] or g[5])+' '+str(round(distance(pt,g[1:3])))+' m straight-line'
  obs=[]
  for code in codes:
   d=self.data[code];row=get_pair(code,d);s=d['schema'][0]
   if code[:2]=='gy':
    assert d.get('listed_provider'),code
    if kind!='diagnostic':assert d['listed_provider'][0]==op,(code,d['listed_provider'],op)
   x=y=dev=''
   coords=[s['geo']] if 'geo'in s else [q for q in d.get('card_data',[]) if 'latitude' in q and 'longitude'in q]
   if len(coords)==1:
    x,y=float(coords[0]['latitude']),float(coords[0]['longitude'])
    if self.city in ['sh','bj','sz']:dev=round(distance(gcjwgs(x,y),pt))
    elif kind!='diagnostic' and code!='kl9':assert distance(pt,(x,y))<60,(code,x,y,pt)
   shot='evidence/'+self.city+'/'+hashlib.sha256(d['url'].encode()).hexdigest()[:16]+'.json'
   assert Path(shot).exists()
   row.update(source_scope=word[code] if isinstance(word,dict) else word,source_lat_raw=x,source_lon_raw=y,gcj_hypothesis_distance_m=dev,snapshot=shot)
   if notes and code in notes: row['pair_check']+=' '+notes[code]
   obs.append(row)
  if kind=='diagnostic': route=q='';assert regret==''
  else:
   assert regret in ['22','21','12']
   route,q=band(obs,self.city);assert route
   assert not any('Display differs' in o['pair_check']for o in obs)
  for code,row in zip(codes,obs):
   row.update(visit=visit or codes[0],group='E',name=names[0],native=names[1],aliases=' | '.join(names),candidate_link=identity,area=area,addr=addr,lat=pt[0],lon=pt[1],pin_label=label,pin_kind=pintype,pin_id=pin,pin_url=target,rail_entry=rail,q_for_same_activity=q,route=route,payoff=story,access=access,comparison=comparison,caveat=caveat,context_url=self.data[context]['url']if context in self.data else context,additional_url='',use=kind,operator=op,schema_r=row['schema_r'],regret_hint=regret)
   assert row.keys()==set(fields),set(fields)^row.keys()
   self.rows.append(row)
 def write(self):
  rows=self.rows
  assert len(set(r['url']for r in rows))==len(rows)
  path=Path(self.city+'.tsv')
  with path.open('w')as fp:
   w=csv.DictWriter(fp,fieldnames=fields,delimiter='\t',lineterminator='\n')
   w.writeheader();w.writerows(rows)
  print(path,len(rows))
  for r in rows:print(r['visit'],r['use'],r['pin_id'],r['source_id'],r['r'],r['v'],r['route'],r['q_for_same_activity'])
