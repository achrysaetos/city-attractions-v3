"""Reader-facing data plus a legible evidence trail. Requires the city's preserved first pass."""
from review import *
import base64,html,gzip,urllib.parse,unicodedata
from xml.sax.saxutils import escape as xml
from contextlib import ExitStack
from zipfile import ZipFile,ZIP_DEFLATED
from datetime import datetime,timezone
prefix=root/'kit'
def safe(v):
 if v is None:return ''
 if type(v)in(int,float):return str(v)
 v=re.sub(r'[\x00-\x09\x0b-\x1f\x7f]',' ',str(v)).replace('\n',' ')
 return "'"+v if re.search(r'^\s*[=+\-@]',v)else v
def join(v,glue=' | '):return glue.join(str(x) for x in v if x is not None and x!='')
def round3(v):return round(v,3)if v is not None else None
def round6(v):return round(v,6)if v is not None else None
def osm_ref(s):return 'https://www.openstreetmap.org/'+dict(n='node',w='way',r='relation')[s[0]]+'/'+s[1:] if s else ''
def grade(x):return tuple(map(int,x))
def riskys(p):return p['stable']and not p['different']and not p['tick']and p['m']>=2
def proper(u):return u if str(u).startswith(('https://','http://'))else ''
def stats(p):
 return [p['rank'],p['cr'],p['evidenceRank'],p['name'],p['native'],p['area'],p['category'],p['tag'],p['priority']]
def aliasname(c,k):return c+'-'+k if k else ''
def status(x):return {'Selected':'Selected','Visitor test':'Visitor test','Below':'Below threshold','Unlocated':'Unverified pin','Closure flag':'Closure flag','Scope':'Out of scope','No match':'No exact record'}.get(x,x)
class TableSet:
 def __init__(self,d):
  self.base=d;self.paths={};self.counts=Counter();self.fields={};self.done=ExitStack()
 def emit(self,filename,header,data):
  if filename not in self.paths:
   target=self.base/(filename+'.csv')
   target.parent.mkdir(parents=True,exist_ok=True)
   fp=self.done.enter_context(target.open('w',encoding='utf-8-sig',newline=''))
   self.paths[filename]=csv.writer(fp,quoting=csv.QUOTE_ALL,lineterminator='\r\n')
   self.fields[filename]=header.split('|')
   assert len(set(self.fields[filename]))==len(self.fields[filename]),filename
   self.paths[filename].writerow(self.fields[filename])
   self.counts[filename]=0
  for row in data:
   assert len(row)==len(self.fields[filename]),(filename,len(row),len(self.fields[filename]),str(row)[:108])
   self.paths[filename].writerow([safe(x)for x in row])
   self.counts[filename]+=1
 def close(self):
  self.done.close()
  return dict(self.counts)
 def __enter__(self):return self
 def __exit__(self,*a):self.close()
COLORS={'A':'087368','S':'3f5a9c','F':'b34528','R':'875d18','E':'844390'}
IDENT='Atlas ID|City|City rank|Category rank|Evidence rank|Place|Local name|District|Category|What to expect|Priority'
GEO='Address or start|Latitude|Longitude|Pin note|Pin source|Map|Google Maps|Nearby station|Straight line metres|Station source'
PROOF='Lead stars|Lead count|Lead count rounded|Lead display|Combined stars|Adjusted stars|Evidence index|Qualifying paths|Platforms|Supporting platforms|Lead source|Lead URL|Lead source date'
def places(d,meta,rows):
 city=meta['city']
 origin=meta['origin']
 c=meta['code']
 def editor(p):
  v=p.get('guides',{})
  return [origin['name'],origin['url'],p['range'],len(v['links']) if v else None,v.get('families'),yn(v['recent']) if v else None,yn(v['beyond']) if v else None,v.get('origin'),v.get('because'),join(aliasname(c,x) for x in v.get('links',[]))]
 def details(p):
  st=p['station']or['',None,'']
  lead=p['proof'][0]
  return [p['uid'],p['cityname'],*stats(p),p['why'],p['note'],p['site'],join([meta['routes'][i]['title']for i in p['walks']]),*grade(p['grade']),
    p['addr'],p['lat'],p['lon'],p['pinnote'],p['pinSource'],p['map'],p['google'],st[0],st[1],osm_ref(st[2]),
    p['rating'],p['reviews'],yn(p['rounded']),p['shown'],round6(p['avg']),round6(p['adj']),p['score'],join(p['bands']),len(p['proof']),p['m'],lead['source'],lead['url'],lead['date'],
    p['b'],round6(p['parts'][0]*45),round6(p['parts'][1]*45),p['parts'][2],p['positions']['20'],p['positions']['70'],
    yn(riskys(p)),yn(p['stable'])if len(p['proof'])>1 else 'Untested',yn(p['different']),yn(len(p['tick'])),yn(p['roundrisk']),yn(p['smaller']),
    join(z['source']+' '+str(z['rating'])+' ('+z['shown']+') '+z['url']for z in p['proof']),join(p['aliases']),*(p.get('start',{}).get(v,'')for v in ['what','label','lat','lon','map','source']),*(p.get('access',{}).get(v,'')for v in ['label','note','link']),*editor(p)]
 h=IDENT+'|Why go|Visit tip|Visitor information|Outings|Distinctiveness|Payoff|'+GEO+'|'+PROOF+'|City reference|Rating points|Volume points|Agreement points|Rank at 20 for volume|Rank at 70 for volume|Strongest support|Holds without any one platform|Spread at least 0.4|At risk from 0.1 star|At risk from count rounding|At risk with 20 percent less volume|All listings|Other names|Approach|Start point|Start latitude|Start longitude|Start map|Start source|Timing|Calendar note|Notice link|Reference station|Reference station source|Straight line metres to reference station|Guide matches|Publisher groups|Recent guide match|Match outside top two publishers|Change since first shortlist|Why the decision changed|Guide IDs'
 d.emit('Places',h,(details(p)for p in rows))
 city=meta['city'];label=city.replace(' ','-')
 def thin(p):
  return [p['name'],p['native'],p['lat'],p['lon'],p['category'],p['area'],p['tag'],p['rank'],p['priority'],p['why'],p['note'],p['map'],p['site'],p['uid']]
 d.emit('Maps/'+label,'Place|Local name|Latitude|Longitude|Category|District|What to expect|Rank|Priority|Why go|Visit tip|Map|Visitor page|Atlas ID',(thin(p)for p in rows))
 def feature(p):
  props={k:p[k]for k in ['uid','rank','cr','evidenceRank','name','native','area','category','tag','priority','why','note','site','map','rating','reviews','shown','rounded','avg','score','addr','pinnote','pinSource']}
  props.update(referenceStation=origin['name'],referenceMetres=p['range'])
  if p.get('guides'):
   g=p['guides']
   props.update(matchedArticles=len(g['links']),publisherGroups=g['families'],withRecentMatch=g['recent'],beyondTopTwo=g['beyond'],decision=g['origin'])
  if p.get('start'):props.update(start=p['start']['label'],startMap=p['start']['map'])
  if p.get('access'):props.update(calendar=p['access']['note'],noticeLink=p['access']['link'])
  return {'type':'Feature','id':p['uid'],'geometry':{'type':'Point','coordinates':[p['lon'],p['lat']]},'properties':{**props,'city':city,'marker-color':'#'+COLORS[p['group']],'source':p['proof'][0]['url']}}
 features=[feature(p) for p in rows]
 write(d.base/f'Maps/{label}.geojson',{'type':'FeatureCollection','name':'City Atlas — '+city,'attribution':'Selected map data © OpenStreetMap contributors, ODbL 1.0','features':features})
 kml=['<?xml version="1.0" encoding="UTF-8"?>','<kml xmlns="http://www.opengis.net/kml/2.2"><Document>',f'<name>City Atlas · {xml(city)}</name>','<description>Selected map data © OpenStreetMap contributors, ODbL 1.0. See the included credit file.</description>']
 for g,cat in CATS.items():
  tint=COLORS[g]
  kml.append(f'<Style id="style{g}"><IconStyle><color>ff{tint[4:6]+tint[2:4]+tint[:2]}</color><scale>1</scale></IconStyle></Style>')
 for g,cat in CATS.items():
  kml.append(f'<Folder><name>{xml(cat)}</name>')
  for p in rows:
   if p['group']!=g:continue
   desc=join([p['native'],p['area'],p['priority'],p['why'],p['note'],p['map']],'\n')
   kml.append(f"""<Placemark id="{p['uid']}"><name>{p['rank']}. {xml(p['name'])}</name><description>{xml(desc)}</description><styleUrl>#style{g}</styleUrl><Point><coordinates>{p['lon']},{p['lat']},0</coordinates></Point></Placemark>""")
  kml.append('</Folder>')
 kml.append('</Document></kml>')
 (d.base/f'Maps/{label}.kml').write_text('\n'.join(kml))
 by={p['key']:p for p in rows}
 def entryref(v):
  return [city,v['name'],v['local'],v['note'],v['group'],v['reason'],v['rating'],v['count'],v['source'],v['url'],len(v['links']),v['n'],join(aliasname(c,k)for k in v['links']),join(str(i+1)for i in v['walks']),join(meta['routes'][i]['title']for i in v['walks'])]
 d.emit('Area-notes','City|Area with no separate rank|Other name|How to explore|Why unranked|Detail|Lead stars|Count|Review source|Lead URL|Articles|Publisher groups|Guide IDs|Outing numbers|Outings',(entryref(v)for v in meta.get('contexts',[])))
 d.emit('Separate-activities','City|Atlas ID|Visit|Activity ID|Activity|Why counted separately|Path|Source|Stars|Reviews|URL|Date',
  ([city,p['uid'],p['name'],aliasname(c,z['key']),z['title'],z['note'],z['path'],o['source'],o['rating'],o['reviews'],o['url'],o['date']] for p in rows if p.get('activity') for z in [p['activity']] for o in z['links']))
 route_rows=[]
 for i,plan in enumerate(meta['routes']):
  ps=[by[k]for k in plan['ids']]
  for j,p in enumerate(ps):
   route_rows.append([city,i+1,plan['title'],j+1,p['uid'],p['name'],p['native'],p['category'],p['area'],p['map'],p['site'],p['note'],pin_distance(p,ps[j-1])if j>0 else None,plan['length'],plan['info']])
 d.emit('Outings','City|Outing|Title|Stop|Atlas ID|Place|Local name|Category|District|Map|Visitor page|Visit tip|Metres from previous pin|Total straight line metres|Plan',route_rows)
 return features
def disposition(b,x):
 k=x['key']
 source='Selected note'if k in b.included else 'Individual or grouped review' if k in b.reasons else 'Rule'
 return [status(b.outcome(k)),source,b.reason(k)]
def evidence(d,b,meta,rows):
 c=b.c;city=names[c];by={p['key']:p for p in rows}
 aid=lambda k:aliasname(c,k)
 ref=P['scales'][c]
 def point(x):
  k=x['key'];a=by.get(k,{})
  comp=b.checks.get(k,{})
  def assess(key):return yn(comp[key])if key in comp else ''
  def field(key):return join([aid(t)for t in comp.get(key,[])])
  return [aid(k),city,a.get('name')or x['name'],a.get('native')or x['native'],x['area'],CATS.get(x['g'],'Other'),CATS.get(x['auto'],'Other'),
   *disposition(b,x),a.get('rank'),a.get('priority'),x['r'],x['v'],round6(x['q']),round6(x.get('adjusted')),ref,
   x['index']if x['g']in CODES else None,x['band'],join(x['routes']),x['agreement'],join(aid(t)for t in x.get('veto',[])),
   x['state']=='Unlocated'and yn(bool(x['band']))or'',x['lat'],x['lon'],x['proof'],x['pinnote'],x['addr'],join(x['alt']),join(x['tags']),
   len(x['obs']),join(aid(o['key'])for o in x['obs']),x['source'],x['url'],x['obs'][0]['date'],
   assess('different'),field('tick'),field('loss'),assess('roundrisk'),assess('smaller'),assess('tight'),assess('more'),assess('higher'),field('change'),field('alone'),join(aid(t)for t in b.repeated.get(k,[]))]
 ordered=sorted(b.arr,key=lambda x:(status(b.outcome(x['key']))!='Selected',x['key']not in by,by.get(x['key'],{}).get('rank',999),x['state']!='Review',x['g'],-x['v'],x['key']))
 d.emit('Evidence/Decisions','Candidate ID|City|Place|Local name|District|Category|Initial machine type|Outcome|Basis|Explanation|Published rank|Priority|Lead stars|Lead count|Combined stars|Adjusted stars|City reference|Evidence index|First qualifying path|All qualifying paths|Supporting platforms|Veto source IDs|Would meet numerical thresholds if located|Latitude|Longitude|Pin source|Pin note|Address|Listed names|Source tags|Platform count|Source IDs|Primary platform|Primary listing|Date|Spread at least 0.4|Failing after one 0.1 star drop|Failing after omitting one source|Count rounding risk|20 percent less volume risk|Risk at all ratings minus 0.05|One 0.1 star rise could qualify|25 percent more volume could qualify|Passes if one source removed|Source that qualifies alone|Previous IDs',(point(x)for x in ordered))
 def use(k,o,why):
  z=record(o)
  included=k in by
  return [aid(o['key']),city,aid(k),why,yn(why=='Used' and included),z['type'],z['source'],z['rating'],z['reviews'],yn(z['rounded']),z['shown'],z['date'],z.get('modified'),z['batch'],
   o['name'],o.get('native',''),o['url'],z['listpage'],o.get('listpage'),o.get('addr'),o.get('lat'),o.get('lon'),join(o.get('cat')or[]),proper(o.get('website')),o.get('placeid'),
   o.get('status'),o.get('recheck'),o.get('rechecknote'),join(o.get('reopen')or[]),o.get('offering'),o.get('scope')]
 def stream(slim=False):
  for x in ordered:
   if slim and x['key']not in by:continue
   for o in x['obs']:yield use(x['key'],o,'Used')
  if not slim:
   for k,o,why in sorted(b.ex,key=lambda y:(y[0],y[1]['key'])):yield use(k,o,why)
 hh='Source ID|City|Candidate ID|Role|Supports selected visit|Platform code|Source|Stars|Count|Rounded|Original display|Access date|Page date if given|Batch|Listing name|Native listing|Listing URL|Rating page|Index URL|Listed address|Listed latitude|Listed longitude|Source categories|Listed website|Google place identifier|Listed status|Status check|Status note|Earlier reopening checks|Program name|Program scope'
 d.emit('Evidence/All-listings',hh,stream())
 d.emit('Selected-listings',hh,stream(True))
 first=read(root/'archive'/f'{c}.json')['records']
 active={o['key']:o for x in ordered for o in x['obs']}
 for o in first:
  orig=active.get(o['key'])
  if orig and orig['batch']=='refreshed'and (o['r']!=orig['r']or o['v']!=orig['v']):
   d.emit('Evidence/Updated-ratings','Source ID|City|Earlier stars|Earlier count|Earlier date|Original page|Later stars|Later count|Later date|Later page',[[aid(o['key']),city,o['r'],o['v'],o['date'],o['url'],orig['r'],orig['v'],orig['date'],orig['url']]])
 keys=defaultdict(list)
 for x in b.arr:
  keys[x['key']]=[i['key']for i in x['obs']]
 controls=[]
 for q in b.control:
  k=q['ids'][0] if q['ids']else''
  controls.append([q['code'],city,q['source'],q['title'],q['mode'],join(aid(z)for z in q['ids']),status(q['decision']),join(aid(z)for z in q['ranked'])if q['mode']=='direct'else'',q['note'],q['detail'],q['url'],q['list'],q['date'],q['original'],q['position'],q['sampling']])
 d.emit('Checks/Guide-comparison','Test ID|City|Guide|Entry|Match|Candidate links|Decision|Directly selected IDs|Match notes|Decision notes|Reference|List page|Access date|Program as listed|Card position|Sampling notes',controls)
 d.emit('Checks/Search-leads','Lead ID|City|Intended category|Search idea|Other name|Record links|Notes on scope and matching|Related decisions|Selected links including partial',
 ([v['code'],city,CATS[v['g']],v['name'],v['native'],join(aid(t)for t in v['match']),v['note'],join(status(j)for j in v['reason']),join(aid(t)for t in v['selected'])]for v in b.leads))
 d.emit('Checks/Previous-edition','Previous ID|City|Old rank|Old place|Local name|Earlier category|Current candidate|Current rank|Decision|What justified it|Matching basis|Matching note|Additional linked IDs to check|Separation in metres|Earlier link',
 ([aid(x['old']),city,x['rank'],x['name'],x['native'],x['category'],aid(x['key']),x['now'],status(x['decision']),x['reason'],x['scope'],x['note'],x['other'],x['shift'],x['url']]for x in b.previous))
 d.emit('Checks/After-first-pass','City|Current candidate|Name|First ID|First screen|New screen|First type|New type|First source keys|New source keys|Why reviewed',
 ([city,aid(k),title,aid(prev),status(old),status(new),CATS.get(g0,g0),CATS.get(g1,g1),before,after,info]for k,title,prev,old,new,g0,g1,before,after,info in b.historyRows))
 d.emit('Checks/Selection-changes','City|Candidate|Place|Revision|Rationale',([city,aid(k),label,kind,note]for k,label,kind,note in b.edited))
 d.emit('Checks/Additional-evidence','City|Candidate|Place|Category|Original source IDs still used|Added or refreshed IDs|Path with original-only evidence|Path with final evidence|Numerical change|Selected',
 ([city,aid(v['key']),v['title'],CATS.get(v['g'],'Other'),join(aid(t)for t in v['old']),join(aid(t)for t in v['new']),v['before'],v['after'],'New coverage'if not v['count']else 'Gained'if v['after']and not v['before']else 'Lost'if v['before']and not v['after']else 'None',yn(v['selected'])]for v in b.delta if v['new']))
 firstrows=[]
 for k,r in b.initial.items():
  t=b.firstid.get(k,{});firstrows.append([city,aid(k),r[3],r[4],CATS[r[1]],r[2],t.get('r'),t.get('v'),round6(t.get('q')),t.get('band'),aid(b.key(k)),status(b.outcome(k))])
 d.emit('Checks/First-pass','City|Original ID|Name|Local name|Category|Grade|Lead stars|Count|Combined|Numerical path|Current ID|Outcome',firstrows)
 d.emit('Checks/Research-notes','City|Category|Subject|Source|Access date|Public information used|Source or candidate keys',
 ([city,CATS.get(cat,cat),label,url,date,note,soft(ks)]for cat,label,url,date,note,ks in manual(c,'discovery.tsv')))

