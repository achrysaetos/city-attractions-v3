from extract import *
from places import rows,savetab,load
def actives(c):
 data=json.load(open(c+'.ta.json'));return {o['key']:o for o in data if o['key'].startswith('p')}
def products(c):
 sel={
 'sg': {'p14017877':('20 Republic Avenue, Nicoll Highway MRT exit A, taxi stand F21','Bike Around Tour guides a four-hour city ride from Nicoll Highway MRT exit A. It takes in the Civic District, Chinatown and Kampong Glam. The meeting point is a street-level taxi stand.'),
 'p23981000':('201 Old Airport Road, Dakota MRT exit B','Bike Around Tour lists a distinct eastern ride from Dakota MRT exit B via Geylang Serai, the Katong area and East Coast Park.'),
 'p20231637':('462 Crawford Lane, #01-57, Singapore 190462','Let’s Go Cook starts at the ground-floor studio on Crawford Lane. The three-hour program combines a wet market visit with hands-on cooking.'),
 'p14105505':('133 New Bridge Road, Chinatown MRT exit E','Monster Day Tours gives exit E of Chinatown MRT as the meeting point. The named nine-tasting program connects hawker stalls with the temples and lanes around South Bridge Road.'),
 'p15097745':('Clarke Quay MRT exit E at street level','Monster Day Tours runs this separate evening program from Clarke Quay MRT exit E via Boat Quay to Lau Pa Sat.'),
 'p13181842':('56 Arab Street, Singapore 199753','Withlocals lists a private tasting walk from 56 Arab Street through Kampong Gelam, Little India and Chinatown.'),
 'p12490390':('Chinatown MRT exit A at street level','Monster Day Tours lists the private nine-tasting option from Chinatown MRT exit A. Its route across three districts overlaps several other tours.')},
 'tw': {'p13285644':('Dongmen MRT exit 5, Xinyi Road','Withlocals lists a private three-hour tasting walk with a start and finish at Dongmen MRT exit 5. The itinerary includes Dongmen Market and the surviving prison wall.')},
 'hk': {'p13203915':('Tin Hau MTR exit A1, King’s Road','Secret Food Tours lists its Tin Hau tasting walk at MTR exit A1. The itinerary pairs a local market and temples with roast goose and dim sum.'),
 'p11457460':('Outside 33 Des Voeux Road West, Sheung Wan','Hello Hong Kong lists a small-group food tour from the Soho House entrance in Sheung Wan to Wan Chai. The product lists Graham Street Market and a tram leg.')}
 }[c]
 data=actives(c);obs=[];disc=[]
 for k,(addr,note) in sel.items():
  o=data[k];m,r=fetch(o['url']);assert m.get('code')==200
  text=textbody(tree(r));stars,vol=re.search(r'Review (\d[.]\d) \d(?:\.\d)? of 5 bubbles \(([\d,]+) reviews\)',text).groups()
  assert (float(stars),int(vol.replace(',','')))==(o['r'],o['v']),(k,stars,vol)
  s=unquote(r.decode('utf8')).replace('\\','')
  s=s[s.find('startEndPoints'):s.find('detailedItineraryDto',s.find('startEndPoints'))]
  assert s.startswith(('startEndPoints":[{"type":"START"','startEndPoints":[{"type":"START_AND_END"')),k
  lat,lon=re.search(r'"latitude":([\d.]+),"longitude":([\d.]+)',s).groups()
  o.update(lat=round(float(lat),7),lon=round(float(lon),7),addr=addr,date=m['date'],joint=k,kind='s',cat=['Bookable tour'],closed=False)
  obs.append(o)
  disc.append(['E',o['name'],o['url'],o['date'],note+' Product reviews only.'+(' See the operator and pin notes for the exact meeting point.' if k in {r[0] for r in rows(c+'.osm')+rows(c+'.pins.manual')} else ' The published start coordinates supply the pin.'),k])
 return obs,disc
def taplaces(c):
 prev={o['key'] for d in load(c,'screen') for o in d['obs']};hidden={v['key'] for k,v,why in json.load(open('../screen/'+c+'.out.json'))}
 ta_all={o['key']:o for o in json.load(open(c+'.ta.json'))}
 added=[]
 for r in rows(c+'.ta.link'):
  if not r:continue
  if len(r)==1:keys=r[0].split();joint='-'
  else:keys=[r[0]];joint=r[1]
  for k in keys:
   if k in prev or k in hidden:continue
   d=ta_all[k].copy();d['joint']=k if joint=='-' else joint
   added.append(d)
 return added
def osmpin(c):
 ps={o[0]:o for o in json.load(open('../common/geo/'+c+'-poi.json'))}
 out=[]
 for k,p,note in rows(c+'.osm'):
  osm=ps[p];u='https://www.openstreetmap.org/'+('node/' if p[0]=='n' else 'way/')+p[1:]
  out.append([k,osm[1],osm[2],u,note])
 return out
def write_add(c):
 obs,disc=products(c)
 obs+=taplaces(c)
 for part in ['wl','more','reviews']:
  p=pathlib.Path(c+'.'+part+'.json')
  if p.exists():obs+=json.load(open(p))
 assert len(obs)==len(set(o['key'] for o in obs))
 json.dump(obs,open(c+'.add.json','w'),ensure_ascii=False,indent=1)
 manual=rows(c+'.pins.manual')
 pins=osmpin(c)+manual
 assert len(pins)==len(set(r[0]for r in pins))
 savetab(c+'.pins.tsv',pins)
 print(c,'added',len(obs),'pins',len(pins))
def docmap(c):
 dd={}
 if c=='tw':
  for i,n,u in rows('tw.travel.tsv'):dd['a'+i]=u
 if c=='hk':
  for n,u,b,listpage in rows('hk.travel.tsv'):
   dd['!'+n]=u;dd['%'+n]=listpage
 if c=='sg':
  for i,u,s in rows('sg.travel.tsv'):dd['s'+i]=u
 for o in json.load(open(c+'.ta.json')):
  dd['@'+o['key']]=o['listpage'];dd[o['key']]=o['url']
 for i,n,u,*other in rows(c+'.m.tsv'):dd['m'+i]=u
 for i,u in rows(c+'.links'):dd[i]=u
 return dd
def write_disc(c):
 _,disc=products(c);dd=docmap(c)
 for source in [c+'.notes',c+'.addon.notes']:
  for ref,g,n,key,note in rows(source):
   u=dd.get(ref,ref)
   m,_=fetch(u)
   assert m.get('code')==200,(n,ref,u,m)
   assert g in 'ASFRE' and len(g)==1
   assert ':' not in note and ';' not in note,(n,note)
   disc.append([g,n,u,m['date'],note,key])
 seen=set()
 for row in disc:
  dkey=(row[0],row[1],row[2],row[4])
  assert dkey not in seen,dkey
  seen.add(dkey)
 savetab(c+'.discovery.tsv',disc)
 print(c,'evidence notes',len(disc))
def printdoc(c,args):
 dd=docmap(c);d2={}
 if c=='sg':d2={u:s for i,u,s in rows('sg.travel.tsv')}
 if c=='hk':d2={listpage+'|'+n:clean(tree(b.encode()).text_content()) for n,u,b,listpage in rows('hk.travel.tsv')}
 for ref in args:
  u=dd.get(ref,ref)
  m,r=fetch(u)
  if u in d2:s=d2[u]
  elif c=='hk' and ref.startswith('%'):s=d2.get(u+'|'+ref[1:],'')
  else:s=textbody(tree(r))
  print('---',ref,u,'(',len(s),')',m.get('code'))
  if 'FILTER' in os.environ:
   hits=[s[max(0,m.start()-50):m.end()+int(os.environ.get('LEN',160))] for m in re.finditer(os.environ['FILTER'],s,re.I)];print(' | '.join(hits[:int(os.environ.get('MAX',5))]))
  else:print(s[int(os.environ.get('FROM',0)):][:int(os.environ.get('LEN',900))])
if __name__=='__main__':
 op=sys.argv[1]
 if op in ('add','disc','write'):
  for c in sys.argv[2:] or ['tw','hk','sg']:
   if op in ('add','write'):write_add(c)
   if op in ('disc','write'):write_disc(c)
 if op=='doc':printdoc(sys.argv[2],sys.argv[3:])
