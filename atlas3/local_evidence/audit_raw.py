"""Compare archived public visitor observations from Shenzhen and neighbors by platform and source ID."""
import csv, json, re
from pathlib import Path
from collections import defaultdict,Counter
rawdir=Path('../../atlas2/raw')
desk=Path('../china/desk')
cands=json.loads(Path('../candidate/sz.json').read_text())
obs=[o for a in cands for o in a['obs']]
obsmap={o['key']:o for o in obs}
obsids={o['placeid']:o for o in obs if o.get('placeid')}
rows=defaultdict(list)
sums=Counter()
skipped=Counter()
def record(source,o,parent,f,*,is_sz,citycheck=False):
 name=o.get('name') or o.get('poiName') or ''
 if source=='t':r,v=o.get('rating') or o.get('r'),o.get('numRatings') or o.get('v'); key=o.get('key') or 't'+str(o.get('id'))
 if source=='tg':r,v=o.get('tripadvisorRating'),o.get('tripadvisorNumRatings');key='t'+str(o.get('tripadvisorLocationId'))
 if source=='g':r,v=o.get('rating') or o.get('r'),o.get('numRatings') or o.get('v');key=('w' if 'wl' in f.parts else 'g')+str(o.get('id') or f.stem)
 if source=='c':r,v=o.get('commentScore') or o.get('score') or o.get('r'),o.get('commentCount') or o.get('v');key=o.get('key') or 'c'+str(o.get('poiId'))
 try:r=float(r);v=int(v)
 except (TypeError,ValueError):skipped['No pair',source]+=1;return
 if not v or r<1 or r>5:skipped['No pair',source]+=1;return
 uid=o.get('placeId') or ''
 url=o.get('url') or o.get('detailUrl') or o.get('jumpUrl') or ''
 loc=o.get('address') or o.get('addr') or ''
 if not is_sz or citycheck or source in ['g','tg']:
  text=' '+name+' '+loc+' '+url+' '
  local=bool(re.search(r'深圳|Shenzhen|/26/|g297415|广东省(?:南山区|福田区|罗湖区|宝安区|龙岗区)',text,re.I)) or o.get('districtId')==26
  if not local:
   try:
    lat,lon=float(o['latitude']),float(o['longitude'])
    local=22.46<=lat<=22.87 and 113.76<=lon<=114.67 and not re.search(r'Hong Kong|HongKong|Hong-Kong|香港',loc,re.I)
   except:pass
  if not local:skipped['Neighbor',source]+=1;return
 label='match' if key in obsmap else 'same ID' if source=='g' and uid in obsids else 'new'
 k=source+'/'+key if source!='g' or not uid else 'g/'+uid
 rows[k].append({'type':source,'key':key,'name':name,'r':r,'v':v,'addr':loc,'url':url,'ref':parent.get('url') or '','date':parent.get('date') or parent.get('accessed','')[:10],'label':label,'archive':str(f)})
 sums['matched',source]+=1
for source,plat in [('ct','c'),('ta','t'),('wl','g'),('top','g')]:
 for f in sorted((rawdir/source).rglob('*.json')):
  data=json.loads(f.read_text())
  if not isinstance(data,dict):continue
  issz='sz' in f.parts
  for key in ['rows','record','more','related','food','shops']:
   vals=data.get(key,[])
   if not vals:continue
   if key=='record':vals=[vals]
   if key=='related':vals=[z for x in vals.values() if isinstance(x,list) for z in x]
   for o in vals:
    if not isinstance(o,dict):continue
    record(plat,o,data,f,is_sz=issz,citycheck=key in ['more','related','food','shops'] or o.get('districtId',26)!=26)
    if source=='wl':record('tg',o,data,f,is_sz=issz)
for f in [desk/x for x in ['ta-sz.json','food-sz.json','fstats-sz.json','detail-sz.json']]:
 data=json.loads(f.read_text())
 for o in data.values():
  if type(o)==list:
   for rec in o:record('c',rec,rec,f,is_sz=True)
   continue
  if 'items' in o:
   for rec in o['items'].values():record('t',rec,o,f,is_sz=True)
   continue
  if 'key' in o:record('c',o,o,f,is_sz=True)
  for rec in o.get('links',[])+o.get('nearby',[]):record('c',rec,o,f,is_sz=False)
merged=[]
for k,items in rows.items():
 best=max(items,key=lambda x:(x['label']!='new',x['v'],bool(x['addr']),bool(x['url'])))
 merged.append(best)
print('archived high-volume pairs',Counter((o['type'],o['label']) for o in merged if o['v']>=100))
print('all valid pairs',Counter((o['type'],o['label']) for o in merged))
print('input',sums,skipped)
with open('archive_gaps.tsv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(merged[0]),delimiter='\t');w.writeheader()
 for o in sorted(merged,key=lambda x:-x['v']):
  if o['label']!='new':continue
  if o['v']>=100:print(o['type'],o['key'],o['name'],o['r'],o['v'],o['addr'][:27],o['archive'])
  w.writerow(o)
