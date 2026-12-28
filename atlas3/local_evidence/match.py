import json,re,sys
from pathlib import Path
from readcity import allrecords
from coordinates import distance
def find(c,res='.',radius=90,details=False):
 pp=[row for row in json.loads(Path('../common/geo/'+c+'-poi.json').read_text()) if row[3]or row[4]]
 ex=json.loads(Path('../checks/'+c+'.entry.json').read_text())
 ca=[(v['key'],v['lat'],v['lon'],v['name'],v['native'],v['addr']) for v in json.loads(Path('../candidate/'+c+'.json').read_text()) if v.get('lat') and v.get('lon')]
 for u,d in allrecords(c).items():
  if d.get('category')!='detail' or not re.search(res,u):continue
  if not d.get('schema'):print('missing schema',u);continue
  s=d['schema'][0]; geo=s.get('geo')or next((g for g in d.get('card_data',[]) if 'latitude'in g and 'longitude'in g),{})
  if not geo:print('no geo',u);continue
  pt=(float(geo['latitude']),float(geo['longitude']))
  print(s['sku'],s['name'][:40],pt,s.get('address',{}).get('streetAddress',''),s['rating']['ratingValue'],s['rating'].get('reviewCount'))
  def nearby(items,r=radius,lim=5):
   z=[]
   for a in items:
    if abs(a[1]-pt[0])>.015 or abs(a[2]-pt[1])>.018:continue
    dt=distance(pt,a[1:3])
    if dt<=r:z.append((dt,a))
   return sorted(z)[:lim]
  print('OSM',' | '.join(f"{dt:.0f}m {a[0]} {str(a[3]or a[4])[:28]}"for dt,a in nearby(pp,lim=5)))
  print('Candidates',' | '.join(f"{dt:.0f}m {a[0]} {str(a[3]or a[4])[:23]} {a[5][:34]}" for dt,a in nearby(ca,lim=4)))
  print('Rail',' | '.join(f"{dt:.0f}m {a[0]} {str(a[3]or a[4])[:18]} {str(a[6])}" for dt,a in nearby([q for q in ex if q[5]=='Rail'],r=1100,lim=2)))
  if details:
   seen=[]
   for t in d.get('visitor_facts',[]):
    if any(t in a for a in seen) or len(t)>200:continue
    if not re.search(r'時長|地[址點]|集合|預訂|學習|導師|地鐵|[0-9]號|樓|介面|教室|帶回|體驗|手作|製作|限定|技法|使用|歲|料理|先生|工房|分鐘|time|hour|minute|[a-z]ate\b|exit|road|street|people|cook|learn|traditional|make|join|prepare',t,re.I):continue
    if '人參加' in t:continue
    if len(t)>18:seen.append(t)
   print(*[t[:138] for t in seen[:6]],sep='\n')
if __name__=='__main__':
 find(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else '.',int(sys.argv[3]) if len(sys.argv)>3 else 90,len(sys.argv)>4)
