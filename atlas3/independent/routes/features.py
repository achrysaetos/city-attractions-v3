import sys
sys.dont_write_bytecode=True
from read import *
for q in sys.argv[1:]:
 c,k,rad,pattern=q.split(':')
 places,r=loads(c)
 pois=json.loads((root/'common/geo'/f'{c}-poi.json').read_text())
 pois.extend([x[3],x[0],x[1],x[2],x[4],'station',''] for x in json.loads((root/'common/geo'/f'{c}-stations.json').read_text()))
 a=places[k]
 print(c,k,a['name'],a['lat'],a['lon'],a.get('station'),a.get('addr'))
 el=[]
 for b in pois:
  if abs(a['lat']-b[1])>int(rad)/111180:continue
  if re.search(pattern,' '.join(map(str,b[3:])),flags=re.I):
   d=dist(a,{'lat':b[1],'lon':b[2]})
   if d[0]<int(rad):el.append((d,b))
 for d,b in sorted(el):print(*b[:5],d)
