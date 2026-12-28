from sample import *
import unicodedata
from difflib import SequenceMatcher
def slug(s):
 s=unicodedata.normalize('NFKD',s or '').casefold();return ''.join(x for x in s if x.isalnum())
def evaluate(c,g,obs):
 if g not in 'ASFRE':return ''
 b=policy['scales'][c]
 p={o['platform']:o for o in sorted(obs,key=lambda o:(o['v'],o['key']))}
 a=sorted(p.values(),key=lambda o:(-o['v'],o['key']))
 n=a[0]['v'];star=a[0]['r']
 valid=[o for o in a if o['v']>=100]
 if any(o['r']<3.5 or (o['r']<3.9 and 4*o['v']>=n) for o in valid):return ''
 q=sum(o['r']*math.sqrt(o['v']) for o in a)/sum(math.sqrt(o['v']) for o in a)
 m=sum(o['r']>=policy['agreement'][g] for o in valid)
 for tag,(floor,factor,head,limit) in policy['bands'][g].items():
  if n>=max(floor,b*factor) and star>=head and q+1e-12>=limit and (tag!='Agreement' or m>=2):return tag
 return ''
def show(c,out):
 ds=candidates(c)
 aliases={p['key']:x for x in ds.values() for p in x['obs']}
 seen=set()
 for f in sorted((root.parent/'atlas2/raw/wl').glob(f'{c}*/*.json'))+sorted((root/'raw/ward').glob(c+'*.json'))+sorted((root/'raw/neighborhood').glob(c+'*.json')):
  for z in json.loads(f.read_text()).get('rows',[]):
   if not z.get('tripadvisorLocationId')or not z.get('tripadvisorNumRatings')or not z.get('tripadvisorRating'):continue
   wk='w'+str(z['id']);tk='t'+str(z['tripadvisorLocationId'])
   p=aliases.get(wk);t=aliases.get(tk)
   if not p or p==t or (wk,tk) in seen:continue
   seen.add((wk,tk))
   if not t:t=dict(key=tk,name='?',band='',addr='',obs=[dict(key=tk,platform='t',r=z['tripadvisorRating'],v=z['tripadvisorNumRatings'])],lat=None,lon=None)
   g=p['g'];a=p['key'];b=t['key']
   if g=='X' or (p['state']=='Below' and t['band'] and b not in vis[c]):continue
   band=evaluate(c,g,p['obs']+t['obs'])
   if (not band and (a in vis[c] or b in vis[c])):phase='lower'
   elif band and not p['band'] and not t['band']:phase='higher'
   elif a in vis[c] and b in vis[c]:phase='both'
   else:continue
   dist=int(distance(p,t))if p.get('lat')and t.get('lat')else '-'
   print(c,g,phase,a,b,dist,p['name'],t['name'],p['r'],p['v'],z['tripadvisorRating'],z['tripadvisorNumRatings'],p.get('addr',''),t.get('addr',''),sep='\t',file=out)
if __name__=='__main__':
 with open('shadow2.tsv','w')as out:
  for c in cities:show(c,out)
