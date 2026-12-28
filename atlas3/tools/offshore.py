"""Add the public ways of the Izu and Ogasawara islands to the Tokyo base, where earlier layers ended at the mainland."""
from model import *
from osmdata import lines,o
from streets import HCLASS
import gzip
def start():
 out=root/'raw/offshore';out.mkdir(exist_ok=True)
 side=defaultdict(list);roads=[];isles=defaultdict(int)
 valid=['Toshima Island','Hachijo','Mikurajima','Aogashima','Ogasawara','Niijima','Oshima','Miyake','Kozushima']
 ranges=[(k,v.bounds)for k,v in bounds('ty').items()if k in valid]
 print(ranges,flush=True)
 mask=o.filter.KeyFilter('highway','natural','waterway','leisure','landuse')
 data=o.FileProcessor('geo/ka.osm.pbf',o.osm.NODE|o.osm.WAY).with_locations('sparse_mem_array').with_filter(o.filter.EntityFilter(o.osm.WAY)).with_filter(mask)
 for way in data:
  if len(way.nodes)<2 or not way.nodes[0].location.valid():continue
  y=way.nodes[0].lat
  if y>35.17:continue
  x=way.nodes[0].lon
  nearby=next((k for k,(l,b,r,t)in ranges if l-.07<x<r+.07 and b-.07<y<t+.07),None)
  if not nearby:continue
  isles[nearby]+=1
  pts=list(lines(way.nodes))
  if len(pts)<2:continue
  tag=way.tags;h=tag.get('highway');n=tag.get('natural');l=tag.get('landuse');w=tag.get('waterway');p=tag.get('leisure')
  if n=='coastline':side['coast'].append(pts)
  elif n=='water'or l in ('reservoir','basin')or w=='riverbank':
   if pts[0]==pts[-1]:side['water'].append(pts)
  elif w in ['river','canal']:side['river'].append(pts)
  elif p in ['park','garden','nature_reserve','recreation_ground']or l in ('forest','grass','meadow')or n in ('wood','grassland'):
   if pts[0]==pts[-1]:side['park'].append(pts)
  elif h in HCLASS:
   if tag.get('area')=='yes' or tag.get('access')in ('no','private') or tag.get('indoor')in('yes','corridor'):continue
   k=HCLASS[h]
   name=tag.get('name:en')or tag.get('name')or''
   if len(name)>42 or ';'in name or len(name)<2:name=''
   if k<=3:side[{1:'main',2:'mid',3:'small'}[k]].append(pts)
   if (k<4 or k==7)and not name:continue
   roads.append((k,name,pts))
 write(out/'shapes.json',side);write(out/'roads.json',roads);write(out/'islands.json',isles)
 print(isles,len(roads),{k:len(v)for k,v in side.items()})
if __name__=='__main__':start()
