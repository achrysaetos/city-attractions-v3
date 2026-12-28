from pathlib import Path
import sys, json, re, math, itertools
root=Path(__file__).resolve().parents[2]
def loads(city):
 d=json.loads((root/'final'/f'{city}.json').read_text())
 return {x['key']:x for x in d['rows']},d['meta']['routes']
cities='sh os sz bj tw hk sg ky ty'.split()
def dist(a,b):
 x=(b['lon']-a['lon'])*math.cos(math.radians(a['lat']))*111300
 y=(b['lat']-a['lat'])*111300
 return round(math.hypot(x,y)), 'N NE E SE S SW W NW'.split()[round(math.atan2(x,y)*4/math.pi)%8], round(x), round(y)
if __name__=='__main__':
 arg=sys.argv[1:]; cc=[x for x in arg if x in cities] or cities
 pattern=r'(?i)\b(north(east|west)?|south(east|west)?|east|west)(ward(s)?|ern(\w*)?|bound)?\b|\b(left|right|across|cross\w{0,3}|head (up|down)|uphill|downhill|mountain\w*|hike|trail|ferry|shore|pier|transfer|return|bus|station|gate|steps|entrance|railway|boat|bridge|lift|before|after)\b'
 for c in cc:
  rows,routes=loads(c)
  if '-n' in arg or '-all' in arg:
   for k,a in rows.items():
    if '-r' in arg and a.get('walks'):continue
    if '-n' in arg and not re.search(pattern,a['note']):continue
    print(c,k,a['name'],a['note'],a.get('pinnote','') if '-p' in arg else '')
   continue
  for i,r in enumerate(routes):
   if '-s' in arg and c+str(i+1) not in arg:continue
   print(c+str(i+1),r['title'],r['length'],r['info'])
   if '-v' in arg:
    prev=None
    for k in r['ids']:
     a=rows[k]
     print(' ',k,a['name'],a['lat'],a['lon'],dist(prev,a) if prev else '',a['note'],a.get('pinnote','') if '-p' in arg else '');prev=a
   else:
    seq=[rows[k] for k in r['ids']]
    print(' ',seq[0]['name'],''.join(" %d%s %s"%(d[0],d[1],b['name']) for a,b in itertools.pairwise(seq) for d in [dist(a,b)]))
