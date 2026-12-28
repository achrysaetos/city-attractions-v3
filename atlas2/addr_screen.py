from finish import *
from geography import bounds,cname
def find(c):
 b=bounds(c)
 a={v:v for v in b}
 if c in CN:
  for f in load('geo/'+c+'.json')['features']:
   name=f['properties']['name'];a[name]=cname(name)
 for x in load(f'data/{c}_final.json'):
  addr=x['addr'];poss=set()
  if not addr:continue
  a0=addr.replace('’',"'").replace('ō','o').replace('ū','u')
  if c in ('os','ky','ty'):
   poss={v for k,v in a.items()if re.search(r'(?:^|\s|,)'+k+r'(?:[- ](?:ku|Ward|City|shi|village|town))\b',a0,flags=re.I)}
  elif c in CN:
   poss={v for k,v in a.items()if ((k.endswith('区')and k in addr) or (not k.endswith('区') and re.search(r'\b'+k.replace('’',"'")+r'(?: District|,)',a0,re.I)))}
  elif c=='tw':
   poss={v for k,v in a.items()if re.search(r'(?:^|, )'+re.escape(k)+r'(?: City)?,',a0,re.I)}
  if len(poss)!=1 or x['area'] in poss:continue
  preferred=poss.pop()
  if preferred not in b:continue
  gap=b[preferred].distance(Point(x['lon'],x['lat']))*111195
  print(c,x['key'],x['name'][:25],x['area'],'>',preferred,int(gap),'m',x['addr'][:80])
for c in sys.argv[1:] or CITIES:find(c)

