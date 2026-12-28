from study import *
from functools import lru_cache
@lru_cache(None)
def load(c):
 arr=json.loads(Path('../../screen/'+c+'.json').read_text())
 return arr,{k:a for a in arr for k in [a['key']]+[o['key']for o in a['obs']]}
def find(c,pat,g='ASFERX',lo=0,review=False):
 arr,d=load(c)
 for a in sorted(arr,key=lambda x:-x['v']):
  if a['g']in g and a['v']>=lo and (not review or a['g']in a['allowed'])and re.search(pat,' '.join(str(x or '')for x in [a['name'],a['native'],*a['alt']]),re.I): print(a['key'],a['g'],a['name'][:38],a['r'],a['v'],a['allowed'])
def briefpool(c,keys,addr=True):
 _,d=load(c)
 for k in keys.split():
  a=d[k];print(k,a['g'],a['name'],a['r'],a['v'],round(a['q'],2),a['allowed'],a['area'],a['lat'],a['lon'])
  if not addr:continue
  for o in a['obs']:print(' ',o['key'],o['name'][:41],o['r'],o['v'],(o.get('addr')or'')[:62])
def chart(c,g='A',lo=0,hi=2e7,review=False):
 arr,d=load(c)
 for a in sorted(arr,key=lambda x:-x['index']):
  if a['g']in g and hi>=a['v']>=lo and (not review or a['g']in a['allowed']):print(a['key'],a['g'],a['name'][:36],a['r'],a['v'],a['allowed'])
if __name__=='__main__':exec(sys.argv[1])
