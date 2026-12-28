from audit import *
from sweep import dist
@functools.lru_cache
def geo(c):
 return json.loads((root/'common'/'geo'/f'{c}-poi.json').read_text())
def nearby(c,n,lat,lon,k='',l=1000):
 vals=[]
 for item in geo(c):
  id,a,b,cn,en,*tags=item
  if abs(a-lat)>l/100000 or abs(b-lon)>l/76000:continue
  if k and not re.search(k,cn+' '+en+' '+' '.join(str(t) for t in tags),re.I):continue
  m=dist({'lat':lat,'lon':lon},{'lat':a,'lon':b})
  if m<=l:vals.append((m,item))
 return sorted(vals)[:n]
def show(c,regex,coord=None):
 for item in geo(c):
  k,a,b,cn,en,*tags=item
  if re.search(regex,cn+' '+en,re.I) and (coord is None or abs(a-coord[0])<coord[2] and abs(b-coord[1])<coord[2]):print(k,a,b,cn,en,*tags[:2])
if __name__=='__main__':show(*sys.argv[1:])
