from rank import *
def osm_url(k):
 return 'https://www.openstreetmap.org/'+{'n':'node','w':'way','r':'relation'}[k[0]]+'/'+k[1:]
def station_records(c):
 p=Path('geo/'+c+'-stations.json')
 retired=Path('release/'+c+'.norail')
 if p.exists() and p.stat().st_mtime>max(Path('station.py').stat().st_mtime,Path('geo/'+c+'-poi.json').stat().st_mtime,Path('geography.py').stat().st_mtime,retired.stat().st_mtime if retired.exists() else 0):return load(p)
 blocked={s.split()[0] for s in retired.read_text().splitlines() if s.strip()} if retired.exists()else set()
 pts=load('geo/'+c+'-poi.json')
 out=[]
 # Station areas mapped as multipolygons do not appear in the node/way extract.
 # Use the named OSM platform stop of each missing Hong Kong interchange.
 if c=='hk':out.extend([[22.3400859,114.2016471,'Diamond Hill','n288704403','鑽石山 Diamond Hill'],[22.2850161,114.1583655,'Hong Kong','n2557051040','香港 Hong Kong']])
 for row in pts:
  if row[5]!='station':continue
  key,lat,lon,local,en,_,rail,kind,operator,ref=row
  if key in blocked:continue
  if c=='hk' and kind=='funicular' and rail=='halt':continue
  if rail in ('construction','proposed','abandoned','subway_entrance','train_station_entrance'):continue
  if c=='tw' and (not (121.42<lon<121.70 and 24.94<lat<25.24) or not any(g.covers(Point(lon,lat))for g in bounds(c).values())):continue
  if which_area(c,lat,lon)[1]>150:continue
  if c in CN:
   if kind not in ('subway','light_rail','monorail','train') and not (en and (kind=='yes' or 'Railway Station' in en)):continue
   if not en:en=''.join(lazy_pinyin(local)).capitalize()
  if c in ('os','ky','ty') and not en:continue
  if c=='hk' and not (kind in ['subway','light_rail','funicular'] or 'MTR' in operator or 'West Kowloon' in en):continue
  if c=='sg' and key in ('w298087579','w1008913157'):en=local
  if c=='sg' and not ('Rapid Transit' in operator or 'LRT' in operator or kind=='subway' or en in ['Imbiah','Resorts World','Beach','VivoCity']):continue
  if c=='tw' and not en:continue
  if len(en)<2 or re.search('倉庫|在建|封闭|不營|閉鎖|建設中|未開業|筹建|规划中|預留|预留|施工中|临时关闭|planned|permanently closed|北口|货运|貨物|遊園|park train|fun ride|cargo|freight|maintenance|under construction|rail yard|depot|ticket office|monorail north|ocean express|駅出入口|ケーブルカー|空港貨物|小火车|station exit|marine railway',local+' '+en+' '+operator,re.I):continue
  en=re.sub(r' Station$','',en)
  if any(en.lower()==r[2].lower() and distance((lat,lon),r[:2])<150 for r in out):continue
  out.append([lat,lon,en,key,local])
 dump(p,out)
 return out
def closest(stations,a,lim=1600):
 # There is no pedestrian route across the runway or the harbour channel.
 if a.get('city')=='sg' and a.get('key')in ('w8889781','w19210'):return None
 # Universal City's station serves the public entrance. Sakurajima is behind the park.
 preferred={('os','w859'):'n267461811',('bj','c75596'):'n6472124842',('bj','c76632'):'n5621379391',('tw','w1145153'):'n689422202',('hk','w30908'):'n2566265627'}
 ref=preferred.get((a.get('city'),a.get('key')))
 if ref:stations=[x for x in stations if x[3]==ref]
 best=None;dist=lim
 for r in stations:
  if abs(a['lat']-r[0])>.019:continue
  d=distance(r[:2],(a['lat'],a['lon']))
  if d<dist:best=r;dist=d
 if not best:return None
 return [best[2],max(round(dist/10)*10,10),best[3]]
if __name__=='__main__':
 for c in sys.argv[1:]:
  ss=station_records(c)
  print(c,len(ss),flush=True)
