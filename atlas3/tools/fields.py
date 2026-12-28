"""Inspect public entrance and junction tags around program meeting points in our local OSM extracts."""
from entrances import *
from qc import loc
def test(region,centers,out):
 origin=root.parent/'atlas2/geo'/f'{region}.osm.pbf'
 rec={k:[]for k in centers}
 f=o.FileProcessor(str(origin),o.osm.NODE).with_filter(o.filter.KeyFilter('barrier','entrance','public_transport','crossing','amenity','shop','addr:street','addr:housenumber','building','highway','tourism','historic','office','name','service'))
 for m in f:
  if not m.location.valid():continue
  point=(m.location.lat,m.location.lon)
  r=m.tags
  if r.get('access')in('private','no'):continue
  if not any(s in r for s in ('name','addr:street','addr:housenumber','entrance','barrier','public_transport','crossing','shop','tourism','historic','office','amenity')):continue
  for k,(y,x,d) in centers.items():
   if abs(y-point[0])>d/110000 or abs(x-point[1])>d/82000:continue
   distance=loc(point,(y,x))
   if distance>d:continue
   attrs=['%s=%s'%(i,s)for i,s in dict(r).items()if i in ('name','name:en','addr:street','addr:housenumber','barrier','highway','entrance','amenity','shop','railway','ref','tourism','office','historic','public_transport')]
   if attrs:rec[k].append([distance,'n'+str(m.id),*point,' '.join(attrs)])
 for k,l in rec.items():
  rec[k]=sorted(l);print(k,len(l))
 write(root/f'checks/{out}.nodes.json',rec)
if __name__=='__main__':test('sh',{'park':(31.21827,121.45204,170),'jic':(31.25318,121.50335,240),'film':(31.012221,121.307107,320)},'sh')

