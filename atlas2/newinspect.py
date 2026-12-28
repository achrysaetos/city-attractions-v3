from assist import *
from urllib.parse import urlsplit
from scipy.spatial import cKDTree
def inspect(c,start=1,n=500,target='new'):
 d=all_rows(c);rr=candidates(c,d);g=get_guide(c);pins=load('geo/'+c+'-poi.json')
 tg=set(s.strip().split()[2]for s in Path('logs/'+c+'.possible').read_text().splitlines())
 tree=cKDTree([(y[1]*111200,y[2]*96000)for y in pins])
 old=load('checks/baseline/'+c+'_final.json')
 for idx,a in enumerate(rr,1):
  k=a['key']
  if target=='new' and (k not in tg or k in g)or idx<start or idx>n:continue
  adr=(a.get('addr') or'')[:105]
  lab=a.get('website')or'';lab=urlsplit(lab).hostname or ''
  ds,ks=tree.query([a['lat']*111200,a['lon']*96000],6)
  names=[str(int(dist))+' '+(pins[oi][3]or pins[oi][4]or'')[:23] for dist,oi in zip(ds,ks) if dist<47]
  close=[(round(distance((p['lat'],p['lon']),(a['lat'],a['lon']))),p['key'],p['name'][:23])for p in old if abs(p['lat']-a['lat'])<.00061 and abs(p['lon']-a['lon'])<.00071]
  print(idx,k,a['name'][:34],a['area'],adr[:59],lab[:24],', '.join(names[:3]),str(close) if close else '')
if __name__=='__main__':inspect(sys.argv[1],*map(int,sys.argv[2:4]))
