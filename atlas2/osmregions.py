from osmdata import *
def runarea(c):
 cities=PAR[c].split()
 print(utc(),c,cities,flush=True)
 mul={ci:[] for ci in cities}
 def filt():return o.filter.TagFilter(('natural','water'),('landuse','reservoir'),('waterway','riverbank'),('natural','wood'),('leisure','park'),('leisure','garden'),('leisure','nature_reserve'),('landuse','forest'),('leisure','golf_course'),('natural','beach'))
 target=o.FileProcessor('geo/'+c+'.osm.pbf').with_locations('sparse_mem_array').with_areas(filt()).with_filter(o.filter.EntityFilter(o.osm.AREA)).with_filter(filt())
 for a in target:
  if a.from_way():continue
  t=a.tags
  water=t.get('natural')=='water' or t.get('landuse')=='reservoir' or t.get('waterway')=='riverbank'
  layer='water' if water else 'park'
  for ring in a.outer_rings():
   loc=ring[0].location
   if not loc.valid():continue
   x,y=loc.lon,loc.lat
   targets=[ci for ci in cities if BBOX[ci][0]-.12<=x<=BBOX[ci][2]+.12 and BBOX[ci][1]-.12<=y<=BBOX[ci][3]+.12]
   if not targets:continue
   shell=list(lines(ring))
   if len(shell)<4:continue
   holes=[list(lines(r)) for r in a.inner_rings(ring)]
   for ci in targets:mul[ci].append([layer,shell,holes,t.get('name') or '',t.get('name:en') or '',str(a.orig_id())])
 for ci in cities:
  dump('geo/'+ci+'-mul.json',mul[ci])
  print(utc(),ci,len(mul[ci]),Counter(x[0] for x in mul[ci]),flush=True)
if __name__=='__main__':
 for c in sys.argv[1:]:
  try:runarea(c)
  except Exception as e:
   import traceback;traceback.print_exc()
