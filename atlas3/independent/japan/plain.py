from match import *
from types import SimpleNamespace
sys.dont_write_bytecode=True
sys.path.insert(0,'../../tools')
from qc import loc
z=sys.argv[1]
items,seeds=load(z)
d={x['key']:x for x in items}
a=SimpleNamespace(arr=items,pins={x['key']:(x['lat'],x['lon'])for x in items})
p={}
def proof(x):return ','.join(o['key'][0]+str(o['r'])+'/'+str(o['v']) for o in x['obs'])
def details(keys):
 for k in keys.split():
  if k not in d:print(k,'No key');continue
  x=d[k];print(k,x['g'],x['name'][:40],proof(x),x['area'],x['addr'][:63],x['band'],x['state'],x['web'][:49])
def find(regex,g='ASRFE',lower=0,limit=20):
 out=[x for x in items if x['g'] in g and x['v']>=lower and re.search(regex,' '.join([x['name'],x['native']]+x['alt']),re.I)]
 print(len(out),'hits')
 details(' '.join(x['key']for x in out[:limit]))
if __name__=='__main__':exec(sys.argv[2])
