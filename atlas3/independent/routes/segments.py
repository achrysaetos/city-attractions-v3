"""Diagnostic search within small walking corridors in the local OSM extracts.
No traffic, terrain or hours model. This is a map plausibility check only.
Use explicit human-written trip points and match exact nodes where known.
Report links omitted for closure or restricted access in sensitive corridors.
"""
import sys, gzip, json, re, math, collections, heapq
sys.dont_write_bytecode=True
from read import *
sys.path.insert(0,str(root.parent/'atlas2'/'packages'))
import osmium
def point(c,k):
 if isinstance(k,tuple):return k
 a=loads(c)[0][k.split('.')[0]]
 if k.endswith('.start'):a=a['start']
 return a['lat'],a['lon']
walks={
 'ky':[('Ninenzaka',250,['w36789',(34.997998,135.780804),(34.998733,135.780816),'j3030237582','w115685']),('The Kamo',270,['w4823861','w394941','w4809115','w125652'])],
 'tw':[
 ('Jiantanshan',600,['w126782',(25.085011,121.540103)]),
 ('Qixing-Lengshuikeng',600,['w461643',(25.166162,121.563312)]),
 ('Xiaoyoukeng',600,['w126713','w461643']),
 ('Xiangshan',520,['w79224',(25.027132,121.573130),(25.026875,121.574162)]),
 ('Raohe Street',320,['w79089',(25.050784,121.572885),(25.050861,121.572997),(25.051189,121.573249),(25.05155,121.5769)]),
 ('Zhishan',300,['w953',(25.100017,121.550006)]),
 ],
 'hk':[
 ('Sha Tin',440,['w28064','d1262280']),
 ('The Peak',450,['w64',(22.278168,114.14681),'w64','w36838','w1081148']),
 ],
 'sg':[
 ('Kelong',300,['w212804.start','w212804',(1.409331,103.896565)]),
 ('MBS',430,[(1.282555,103.858653),'w19198']),
 ],
 'bj':[
 ('Mutianyu',460,[(40.431097,116.556816),(40.432004,116.558803)]),
 ('Old Summer Palace',670,['w19708',(40.012115,116.306635)]),
 ],
}
# Prefer the same feature geometry used in the atlas over coarse planning coordinates.
for x in json.loads((root/'common/geo/tw-poi.json').read_text()):
 if x[0]=='w225008903':walks['tw'][0][2][1]=(x[1],x[2])
 if re.search('六巨石|攝手平臺|攝手平台|冷水坑遊客服務站',str(x[3:5])):print('candidate',x[:5])
def calc(c,src):
 paths=collections.defaultdict(list)
 coords={}
 blocks=[]
 spots=[]
 for name,rad,p in walks[c]:
  zz=list(map(lambda k:point(c,k),p))
  ya,xa=zip(*zz)
  spots.append((name,min(ya)-rad/111100,max(ya)+rad/111100,min(xa)-rad/89000,max(xa)+rad/89000,zz))
 def selected(y,x):
  return next((n for n,ya,yb,xa,xb,p in spots if ya<=y<=yb and xa<=x<=xb),'')
 pc=osmium.FileProcessor(str(root.parent/f'atlas2/geo/{src}.osm.pbf'),osmium.osm.NODE|osmium.osm.WAY).with_locations('sparse_mem_array').with_filter(osmium.filter.EntityFilter(osmium.osm.WAY)).with_filter(osmium.filter.KeyFilter('highway','aerialway','entrance'))
 for w in pc:
  if not len(w.nodes) or not w.nodes[0].location.valid():continue
  n=selected(w.nodes[0].lat,w.nodes[0].lon)
  if not n:continue
  tag=dict(w.tags)
  foot=tag.get('foot','')
  typ=tag.get('highway','')
  name=tag.get('name:en') or tag.get('name') or ''
  if typ in ['motorway','motorway_link','bus_guideway','raceway','busway','elevator','proposed',''] or (typ in ['cycleway','trunk','trunk_link'] and foot not in ['yes','permissive','designated']):continue
  if tag.get('access')in['no','private'] and foot not in ['yes','permissive','designated'] or foot in ['private','no']:continue
  a=None
  ll=[]
  for p in w.nodes:
   if not p.location.valid():continue
   b=p.ref
   coords[b]=(p.lat,p.lon)
   ll.append(b)
  if len(ll)<2:continue
  if ('--exclude-city-view' in sys.argv and '圓山市景步道' in str(tag)) or re.search('封閉|封闭|施工便道|閉鎖|通行止|立入禁止|closed|work(s)? access|危險|崩塌|山崩',str(tag),re.I) or typ=='construction':
   if n=='Jiantanshan' or typ in ['path','steps','footway']:blocks.append((n,w.id,tag,ll))
   continue
  direct=tag.get('oneway:foot') or (tag.get('oneway') if typ in ('steps','path','footway','pedestrian') else '')
  label='w'+str(w.id)+' '+typ+' '+name+(' bridge' if tag.get('bridge') else ' tunnel' if tag.get('tunnel') else '')
  for a,b in zip(ll,ll[1:]):
   dd=haversine(coords[a],coords[b])
   if direct!='-1':paths[a].append((b,dd,label))
   if direct not in ['yes','1','true']:paths[b].append((a,dd,label))
 def near(yx):
  return min((haversine(yx,coords[n]),n)for n in paths)
 def path(ya,xa):
  (d1,a),(d2,b)=near(ya),near(xa)
  print('targets',ya,xa,'direct',round(haversine(ya,xa)),'snaps',round(d1),round(d2),'nodes',a,b)
  q=[(0,a,None,'')];hist={}
  while len(q):
   d,v,prev,label=heapq.heappop(q)
   if v in hist:continue
   hist[v]=(d,prev,label)
   if v==b:break
   for vv,extra,j in paths[v]:
    if vv in hist:continue
    heapq.heappush(q,(d+extra,vv,v,j))
  if b not in hist:print('NO CONNECTION');return []
  z=b;route=[]
  while z!=a:
   dz,prev,j=hist[z];route.append((prev,z,j,dz-hist[prev][0]));z=prev
  out=[]
  for j,grp in itertools.groupby(reversed(route), lambda x:x[2]):
   g=list(grp);dd=sum(x[3] for x in g)
   print('  ', j,round(dd),'m',coords[g[0][0]],'to',coords[g[-1][1]])
   out.extend([v for v,_,_,_ in g])
  print('NETWORK',round(hist[b][0]))
  return out+[b]
 for name,ya,yb,xa,xb,poi in spots:
  print('WALK',name)
  z=[]
  for a,b in itertools.pairwise(poi):
   z+=path(a,b)
  for n,i,tag,ll in blocks:
   if n!=name:continue
   print('BLOCK',name,i,tag,'from',coords[ll[0]],'to',coords[ll[-1]],'shared nodes',sorted(set(z)&set(ll)))
  print(flush=True)
def haversine(a,b):
 y,x=a;v,u=b
 return math.hypot(y-v,(x-u)*math.cos(math.radians((y+v)/2.0)))*111200
for c,src in [('ky','kn'),('bj','bj'),('sg','sg'),('hk','sz'),('tw','tw')]:
 if c in sys.argv:calc(c,src)
