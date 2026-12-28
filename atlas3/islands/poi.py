from places import *
def osm(c,*names):
 ll=json.load(open('../common/geo/'+c+'-poi.json'))
 ds={d['key']:d for d in load(c)}
 for q in names:
  key='';dd=ll
  if ':' in q:
   key,q=q.split(':',1);d=ds[key];la,lo=d['lat'],d['lon']
   dist=lambda x:(((x[1]-la)*111111)**2+((x[2]-lo)*103000)**2)**.5
  lines=[x for x in dd if re.search(q,x[3]+' '+x[4],re.I) and(not key or dist(x)<int(os.getenv('M','1800')))]
  if key:lines.sort(key=dist)
  for x in lines[:int(os.getenv('N','8'))]:print(x[0],x[1],x[2],int(dist(x))if key else '',(x[3]+' '+x[4]).strip()[:70])
if __name__=='__main__':osm(*sys.argv[1:])
