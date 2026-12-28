from v2 import *
from shapely import Point,union_all,make_valid
import mini
for c in sys.argv[1:]or CITIES:
 atlas,_,_=mini.decode(c)
 zones=atlas.get('land')
 land=union_all([make_valid(a)for a in zones[0]])if zones else None
 bodies=atlas.get('water')
 alerts=[]
 for x in load('release/'+c+'_final.json'):
  q=Point(x['lon'],x['lat'])
  sea=q.distance(land)*111185 if land else 0
  wet=max((q.distance(a.boundary)*111185 if a.contains(q)else 0 for a in (make_valid(bodies[0][i]) for i in bodies[1].query(q))),default=0)if bodies else 0
  if sea>14 or wet>18:alerts.append(f"{x['key']} {x['name'][:32]} / {round(sea)}m sea {round(wet)}m water")
 Path('checks/'+c+'.wet').write_text('\n'.join(alerts)+'\n')
 print(c,len(alerts),flush=True)
