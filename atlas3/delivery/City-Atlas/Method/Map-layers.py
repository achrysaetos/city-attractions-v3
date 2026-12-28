"""Export the atlas's simplified OpenStreetMap basemap. Standard library, Python 3.9+.
© OpenStreetMap contributors. The extracted database is available under ODbL 1.0.
These are generalized display features only. Do not use them to navigate.
"""
import json,base64,sys
from pathlib import Path
credit='Map data © OpenStreetMap contributors, ODbL 1.0. https://www.openstreetmap.org/copyright'
def read_map(path):
 return json.loads(Path(path).read_text(encoding='utf-8').split('<script id="data" type="application/json">',1)[1].split('</script>',1)[0])
def paths(blob,layers):
 data=base64.b64decode(blob,validate=True);cur=0
 def unsigned():
  nonlocal cur
  n=shift=0
  while cur<len(data):
   v=data[cur];cur+=1;n|=(v&127)<<shift
   if v<128:return n
   shift+=7
  raise ValueError('Incomplete map')
 def signed():
  a=unsigned();return (a>>1)^-(a&1)
 for key in layers:
  for j in range(unsigned()):
   lines=[]
   for b in range(unsigned()):
    line=[];x=y=0
    for i in range(unsigned()):
     x+=signed();y+=signed()
     line.append([x/50000,y/50000])
    if line:lines.append(line)
   yield key,lines
 if cur!=len(data):raise ValueError('Extra map data')
def feature(key,typ,xy,**other):
 return {'type':'Feature','properties':dict(layer=key,**other),'geometry':{'type':typ,'coordinates':xy}}
def entities(z,layers):
 for key,xy in paths(z['geo'],layers):
  if key in ['land','water','park']:
   if not xy or len(xy[0])<3:continue
   rings=[]
   for i,ring in enumerate(xy):
    if len(ring)<3:continue
    if ring[0]!=ring[-1]:ring.append(ring[0])
    area=sum(a[0]*b[1]-a[1]*b[0]for a,b in zip(ring,ring[1:]))
    if (area>0)!=(i==0):ring.reverse()
    rings.append(ring)
   yield feature(key,'Polygon',rings)
  else:
   xy=[line for line in xy if len(line)>1]
   if xy:yield feature(key,'MultiLineString',xy)
 for lat,lon,name,ref,local,*extra in z['stations']:
  yield feature('station','Point',[lon,lat],name=name,ref=ref,local=local)
 for name,lat,lon,*extra in z['labels']:
  yield feature('district_label','Point',[lon,lat],name=name)
 for lat,lon,angle,span,kind,name in z['roads']:
  yield feature('road_label','Point',[lon,lat],angle=angle,span=span,kind=kind,name=name)
if __name__=='__main__':
 root=Path(__file__).resolve().parent.parent
 data=read_map(root/'City-Atlas.html')
 target=Path(sys.argv[1]) if len(sys.argv)>1 else root/'Basemaps'
 target.mkdir(parents=True,exist_ok=True)
 for code,obj in data['cities'].items():
  city=obj['meta']['city']
  f=target/(city.replace(' ','-')+'.geojson')
  if f.exists():raise FileExistsError('Choose a new output folder. Already present '+str(f))
  feat=list(entities(obj,data['layers']))
  item={'type':'FeatureCollection','name':city,'attribution':credit,'features':feat}
  f.write_text(json.dumps(item,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
  print(city,len(feat))

