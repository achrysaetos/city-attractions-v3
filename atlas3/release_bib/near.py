import json,math,csv,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
C={r['Test ID']:r for r in csv.DictReader(open(root/'builds/proofs/Checks/Guide-comparison.csv',encoding='utf-8-sig')) if re.fullmatch('[a-z]{2}M[0-9]+',r['Test ID'])}
for c in ('sg','tw','hk'):
 B=json.loads((root/f'checks/{c}.M.check.json').read_text())
 osm=json.loads((root/f'common/geo/{c}-poi.json').read_text())
 out={}
 for b in B:
  k=b['code']
  if C[k]['Match']=='direct':continue
  pts=[]
  for r in osm:
   if abs(r[1]-b['lat'])>.00085:continue
   d=round(111195*math.hypot(r[1]-b['lat'],(r[2]-b['lon'])*math.cos(math.radians(b['lat']))))
   if d>85:continue
   if r[5]not in ('restaurant','cafe','bar','fast_food','food_court','pub','bakery','pastry','marketplace','deli','beverages','confectionery','ice_cream','stand','kiosk','food','yes','amenity') and d>10: continue
   pts.append((d,r))
  out[k]=sorted(pts)
  print(k,b['name'][:28], ' | '.join(str(d)+' '+r[3]+(' '+r[4]if r[4]and r[4]!=r[3] else '') for d,r in sorted(pts)[:(7 if c!='sg'else 4)]if d<45))
 (root/f'release_bib/{c}.geo.json').write_text(json.dumps(out,ensure_ascii=False))
