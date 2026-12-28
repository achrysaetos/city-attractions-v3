"""Text and coordinate review, performed after preparing a draft."""
from finish import *
import unicodedata
def token(k):
 return re.sub(r'[^\w一-龥ぁ-ヿ]','',unicodedata.normalize('NFKC',k or '').casefold()).replace('_','').replace('臺','台')
def idx(c):
 p=Path('geo/'+c+'-poi.json')
 names=defaultdict(list)
 for i,lat,lon,local,en,tag,val,*more in load(p):
  if tag in ('railway','public_transport','highway') or val in ['subway','public_transport','platform','station','bus_stop','halt','information','subway_entrance','bus_station']:continue
  for k in set([token(local),token(en)]):
   if len(k)<3 or k.isascii() and len(k)<5:continue
   names[k].append((i,lat,lon,local,en,tag,val))
 return names
def audit(c,rerun=False):
 if rerun:
  s=load('data/'+c+'_final.json')
 else:s=load('checks/baseline/'+c+'_final.json')
 names=idx(c);seen=0
 for x in s:
  q=set(token(n) for n in [x['name'],x['native'],x['origin']]+[r['listing']for r in x['sources']])
  q.add(token(x['name'].split(' · ')[0]))
  if x.get('native'):
   q.add(token(re.split(r'[（(·]',x['native'])[0]))
  pp=[(round(distance((x['lat'],x['lon']),(val[1],val[2]))),val)for k in q if k and len(names.get(k,[])) in [1,2,3] for val in names[k]]
  if not pp:continue
  seen+=1
  pp.sort();d,p=pp[0]
  if d<= (69 if x['group'] in 'CFB' else 105):continue
  print(c,x['key'],x['rank'],x['group'],d,x['name'][:26],'|',p[0],p[3][:23]or p[4][:23],p[5],p[6])
 print('summary',c,seen,len(s),flush=True)
if __name__=='__main__':
 for cc in sys.argv[1:] or list(CITIES):audit(cc.lstrip('+'),cc.startswith('+'))
