from station import *
import osmium as o
def inventory(codes):
 for fn,cities in [('ms',['sg']),('sz',['hk','sz']),('sh',['sh']),('bj',['bj']),('ka',['ty']),('kn',['os','ky']),('tw',['tw'])]:
  if codes and not set(cities)&set(codes):continue
  stations={row[3]:(c,row[2]) for c in cities for row in station_records(c)}
  data={};filename=f'geo/{fn}.osm.pbf'
  q=o.FileProcessor(filename,o.osm.NODE|o.osm.WAY).with_filter(o.filter.KeyFilter('railway','public_transport'))
  for x in q:
   k=('n'if x.is_node() else'w')+str(x.id)
   if k in stations:
    data[k]=dict(x.tags)
  print(fn,len(data),'of',len(stations),flush=True)
  for c in cities:
   tags={k:{'title':name,**data.get(k,{})}for k,(city,name)in stations.items()if city==c}
   dump('checks/'+c+'.railtags.json',tags)
   alerts=[]
   for k,x in tags.items():
    signals={a:v for a,v in x.items()if re.search('closed|opening|access|disused|proposed|construct|start_date|temporary|future|railway:traffic_mode|demolis|^[A-Za-z:]*end_date|abandon',a,re.I)or re.search('construct|proposed|permanent|closed|freight|disused|abandon|停运|建設中|休止|廃止|待开|已封|停運',v,re.I)}
    if signals:alerts.append(k+' '+x['title']+' '+str(signals))
   Path('checks/'+c+'.railalerts').write_text('\n'.join(alerts)+'\n')
def water():
 import mini
 from shapely import LineString,union_all,make_valid
 for c in sys.argv[2:] or CITIES:
  atlas,_,_=mini.decode(c)
  pts={s[3]:s for s in station_records(c)}
  zones=atlas.get('land')
  land=union_all([make_valid(a)for a in zones[0]])if zones else None
  bodies=atlas.get('water')
  cards=[]
  for x in load('release/'+c+'_final.json'):
   if not x['station'] or x['station'][2]not in pts:continue
   lat,lon,station,k,_=pts[x['station'][2]]
   line=LineString([(lon,lat),(x['lon'],x['lat'])])
   sea=line.difference(land).length if land else 0
   channel=sum(line.intersection(make_valid(bodies[0][j])).length for j in bodies[1].query(line)) if bodies else 0
   val=max(sea,channel)*111185
   if val>60:cards.append(f"{x['key']} {x['name'][:34]} | {station} {x['station'][1]}m | {round(val)}m water")
  Path('checks/'+c+'.water').write_text('\n'.join(cards)+'\n')
  print(c,len(cards),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='tags':inventory(sys.argv[2:])
 else:water()
