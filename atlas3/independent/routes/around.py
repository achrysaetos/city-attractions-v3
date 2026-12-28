from read import *
import gzip,collections
def around(c,queries):
 places,r=loads(c)
 pois=json.loads((root/'common/geo'/f'{c}-poi.json').read_text())
 pois.extend([x[3],x[0],x[1],x[2],x[4],'station',''] for x in json.loads((root/'common/geo'/f'{c}-stations.json').read_text()))
 roads=collections.defaultdict(list)
 for l in gzip.open(root.parent/f'atlas2/geo/{c}-local.gz','rt'):
  typ,name,pts=json.loads(l)
  if name: roads[name].extend(pts)
 for q in queries:
  k,rad,pp,rp=q.split(':')
  a=places[k]
  print('\n',c,k,a['name'],a['lat'],a['lon'],a.get('station'),a.get('addr'))
  if pp:
   for b in sorted(pois,key=lambda x:(x[1]-a['lat'])**2+(x[2]-a['lon'])**2):
    if abs(a['lat']-b[1])>int(rad)/111180:break
    if re.search(pp,' '.join(map(str,b[3:])),flags=re.I):
     d=dist(a,{'lat':b[1],'lon':b[2]})
     if d[0]<int(rad):print(b[0],b[3],b[4],b[5],d)
  if rp:
   for n,pts in roads.items():
    if not re.search(rp,n,flags=re.I):continue
    elig=[dist(a,{'lat':y,'lon':x})for x,y in pts if abs(y-a['lat'])<int(rad)/111180]
    elig=[e for e in elig if e[0]<int(rad)]
    if not elig: continue
    print(n,min(elig),'easting',min(e[2] for e in elig),max(e[2] for e in elig),'northing',min(e[3] for e in elig),max(e[3] for e in elig))
if __name__=='__main__':around(sys.argv[1],sys.argv[2:])
