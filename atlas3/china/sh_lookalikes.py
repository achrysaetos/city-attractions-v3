from crosscheck import *
from difflib import SequenceMatcher
def clean(s):
 s=re.sub(r'\([^)]*\)|（[^）]*）|restaurant|branch|bar\b|shanghai|hotel|donglu|the |cuisine|shopping mall|^(?:tian|shang|chinese) ', '', s.lower())
 return re.sub(r'[^a-z0-9\u4e00-\u9fff]+','',s)
def preferred(x):return (x['native']or x['name'])[:22]
def words(x):
 return set(t for a in [x['name'],x.get('native','')]+[o['name']for o in x['obs']]for t in [clean(a)]if len(t)>=4)
def pairs(c='sh',cat='F',minv=10,score=.77):
 slots=[(x,words(x))for x in pool(c)if x['g']in cat and x['v']>=minv]
 for n,(x,xs) in enumerate(slots):
  if x['state']!='Review':continue
  for i,(y,ys) in enumerate(slots):
   if x==y or (y['state']=='Review' and i<n):continue
   if len({o['platform']for o in y['obs']+x['obs']})<=1:continue
   val=0
   for a in xs:
    for b in ys:
     if len(a)<.6*len(b) or len(b)<.6*len(a):continue
     q=SequenceMatcher(None,a,b)
     if q.quick_ratio()<score:continue
     val=max(val,q.ratio())
   if val>=score:print(x['key'],preferred(x),'/',y['key'],preferred(y),y['r'],y['v'],dist(x,y)if y['lat']else '-')
if __name__=='__main__':pairs(*sys.argv[1:3])
