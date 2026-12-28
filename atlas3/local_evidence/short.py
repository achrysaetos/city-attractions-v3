from readcity import *
from coordinates import gcjwgs,distance

def pins(c):
 return json.loads(Path('../common/geo/'+c+'-poi.json').read_text())+json.loads(Path('../checks/'+c+'.entry.json').read_text())
def candidates(c):
 return [(d['key'],d['name'],d['native'],d['alt'],d['area'],d['addr'],d['lat'],d['lon'])for d in json.loads(Path('../candidate/'+c+'.json').read_text())]

def sites(c,p,cm=''):
 matches=[a for a in candidates(c)if re.search(p,str(a),re.I)]
 ps=[a for a in pins(c)if re.search(cm or p,str(a),re.I)]
 print('matches',len(matches),len(ps),'pins')
 print(*[str(a)[:250]for a in matches][:17],*[str(a)[:175]for a in ps][:21],sep='\n')
def facts(c,s,p='.',maxn=16):
 for u,d in allrecords(c).items():
  if s not in u or d['category']!='detail':continue
  print(u)
  seen=[]
  for t in d['visitor_facts']:
   if not re.search(p,t,re.I) or len(t)>340:continue
   if any(t in r for r in seen):continue
   seen.append(t)
  print(*[t[:230] for t in seen][:maxn],sep='\n')
def near(c,lat,lon,rg=160):
 pt=(float(lat),float(lon))
 ps=pins(c)
 for z in [pt]+([gcjwgs(*pt)] if c!='tw' else []):
  print(z)
  print(*['%d %s'%(d,str(t)[:120])for d,t in sorted((distance(z,a[1:3]),a)for a in ps)if d<rg][:15],sep='\n')
def short(c,filt,threshold=74):
 for u,d in allrecords(c).items():
  if filt!='-' and filt not in u:continue
  out=set()
  for h,n in d.get('related',{}).items():
   if not re.search(r'/activity/|/product/|-t\d+/',h):continue
   ll=d.get('card_labels',{}).get(h,n)
   if 'klook' in h: m=re.search(r'([0-5]\.?[0-9]?\s*/\s*5)\s*\(([0-9.K,]+)\)',ll,re.I)
   else:m=re.search(r'(\b[0-5]\.?[0-9]?)\s*\(([0-9.K,]+)\)',ll,re.I)
   if not m:continue
   count=float(m[2].replace('K','').replace(',',''))*(1000 if 'K'in m[2] else 1)
   if count<threshold:continue
   out.add(str((h.split('.com/')[-1],ll[:m.end()]))[:196])
  if out:
   print(u)
   print(*sorted(out),sep='\n')
if __name__=='__main__':
 c=sys.argv[1];m=sys.argv[2];args=sys.argv[3:]
 if m=='sites':sites(c,*args)
 elif m=='near':near(c,*args[:2],int(args[2]) if len(args)>2 else 160)
 elif m=='facts':facts(c,args[0],args[1] if len(args)>1 else '.',int(args[2])if len(args)>2 else 16)
 elif m=='short':short(c,args[0],int(args[1])if len(args)>1 else 74)
