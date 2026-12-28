"""Reproduce coordinate checks. Never substitute nearby reference positions for a named visit."""
import csv,json
from collections import Counter
from pathlib import Path
from coordinates import distance,gcjwgs
reference={
 'kl190642':'n9244847860 n6418679685 n14379502202',
 'kl194466':'n9244847860 n6418679685 n14379502202',
 'kl198807':'n5041248922 n9244982228',
 'kl95224':'w273065517 n5601819421',
 'kk538436':'n8373681408 prior:w420018',
 'kl47399':'n6237192819 prior:w2624442',
 'kl122869':'n8354653152 n6231301635',
 'kl37422':'prior:w6773559 n6237192815',
 'kl86721':'w174579519 n9805620947',
 'kl146179':'n2441090397 prior:w1304134',
 'kl22655':'prior:c142213596 w51801673',
 'kl9':'w96779589 n5093611288',
 'kl71574':'w389183422 w389183744',
 'kl79021':'w967757257',
 'kl192908':'w164169183 prior:w1075899 n4233370929',
 'kl46016':'prior:w67884 n4302905820',
}
mismatches={'kl9':'Conflict between language versions and map. Confirm Tung Chung boarding explicitly.','kl46016':'Conflict between mall name and general city marker.'}
table=[]
for c in 'sz sh bj tw ky os ty hk sg'.split():
 poi={v[0]:v for v in json.load(open('../common/geo/'+c+'-poi.json'))}
 entry={v[0]:v for v in json.load(open('../checks/'+c+'.entry.json'))}
 prior={v['key']:{k:v[k] for k in ('key','name','addr','lat','lon','proof')}for v in json.load(open('../candidate/'+c+'.json'))}
 for r in csv.DictReader(open(('new'if c=='sz'else c)+'.tsv'),delimiter='\t'):
  pid=r['pin_id']; visit=r['visit']
  root=pid if pid in poi or pid in entry else 'prior:'+pid
  refs=reference.get(visit,root).split()
  assert (pid==visit and visit in reference)or root in refs
  co=float(r['lat']),float(r['lon'])
  raw=(float(r['source_lat_raw']),float(r['source_lon_raw']))if r['source_lon_raw']else None
  country=c in ('sh','bj','sz')
  strategy='Provider marker'if pid==visit else 'Address or named map feature'
  if not raw:strategy+=' from text'
  elif country:strategy+=' with mainland offset uncertainty'
  deviations=[]
  for k in refs:
   if k.startswith('prior:'):
    p=prior[k[6:]]
    kind='Baseline public pin';label=p['name'];addr=p['addr']
    anchor=p['lat'],p['lon']; proof=p['proof']
   else:
    p=poi.get(k)or entry.get(k)
    kind='OpenStreetMap feature'if k in poi else 'OpenStreetMap entrance'
    label=p[3]or p[4]or p[5]
    if k in entry and p[6]:label+=' '+p[6]
    addr='';anchor=tuple(p[1:3])
    proof='https://www.openstreetmap.org/'+('way/'if k[0]=='w'else 'node/')+k[1:]
   assert proof.startswith('https://')and label
   dist=round(distance(co,anchor));deviations.append(dist)
   if k==root:assert dist<=1 and proof==r['pin_url'],(c,k,dist,proof,r['pin_url'])
   if raw and country:assert round(distance(gcjwgs(*raw),co))==int(r['gcj_hypothesis_distance_m'])
   if k==root:relation='Proposed visit pin'
   elif k=='prior:c142213596':relation='Boarding wharf'
   elif k=='w389183744':relation='Nearby building labeled Block 2'
   elif kind.endswith('entrance'):relation='Orientation only'
   else:relation='Block or neighborhood only'
   table.append(dict(city=c,visit=visit,use=r['use'],source=r['source'],source_id=r['source_id'],publication=r['url'],pin_id=pid,pin_lat=co[0],pin_lon=co[1],pin_proof=r['pin_url'],pin_method=strategy,raw_to_pin_m=round(distance(raw,co))if raw else '',gcj_hypothesis_to_pin_m=r['gcj_hypothesis_distance_m'],raw_issue=mismatches.get(visit,''),reference_id=k,reference_source=kind,reference_label=label,reference_address=addr,reference_lat=anchor[0],reference_lon=anchor[1],reference_url=proof,pin_to_reference_m=dist,reference_role=relation))
  if pid==visit:assert min(deviations)<80
assert len(set(q['publication']for q in table))==45
with open('block_checks.tsv','w')as f:
 w=csv.DictWriter(f,fieldnames=list(table[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(table)
print(len(table),'reference checks')
for q in table:
 if q['city']in ('ky','os','ty','hk','sg'):
  print(' | '.join(str(q[k])for k in ('visit','source_id','reference_id','raw_to_pin_m','pin_to_reference_m','reference_role')))
