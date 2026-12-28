"""Turn identified place-level observations on pages of nearby attractions into matched rating pairs."""
from qc import *
from urllib.parse import quote
def market(c,pairs):
 js=ROOT/f'staging/{c}.add.json'
 before={r['key']:r for r in rx(js)}if js.exists()else{}
 cand={q['key']:q for q in rx(f'checks/{c}.shopcards.json')}
 memo={r[0]:r for r in rows(f'checks/{c}.resolved.tsv')}
 for k,j,g,*more in pairs:
  ref=cand[k];observed=ref['refs'][0];name=ref['name']
  page=observed['source']+'#:~:text='+quote(name,safe='')
  cat={'p':'Shopping','s':'Attraction','r':'Restaurant'}[ref['kind']]
  url=page if ref['kind']=='p'else ref['url']
  d=dict(key=k,name=name,native=name,joint=j,kind=ref['kind'],cat=[cat],r=observed['r'],v=observed['v'],url=url,source='Ctrip',listpage=ref['url']if ref['kind']=='p'else observed['source'],ratingpage=page,date=observed['date'],card=observed['parent'],distance=observed['distance'],addr='',lat=None,lon=None)
  if k in before:assert before[k]==d,(before[k],d)
  before[k]=d
  if g!='-':amend(c,'types',[(j,g)])
  memo[k]=[k,j,g,name,observed['parent'],observed['distance'],observed['r'],observed['v'],*more]
  print(k,j,g,name,observed['r'],observed['v'])
 js.write_text(json.dumps(list(before.values()),ensure_ascii=False,separators=(',',':')))
 save(f'checks/{c}.resolved.tsv',memo.values())
def resolve(c,s):
 pairs=[]
 for line in s.strip().splitlines():
  if line.strip():pairs.append(line.strip().split(' ',3))
 market(c,pairs)
def leads(c,pat=None,pinned=True,limit=120,primary=None):
 a=Q(c)if (ROOT/f'candidate/{c}.json').exists()else Q(c,'checks/preview')
 out=[x for x in a.arr if (not pinned or x.get('lat'))and(not primary or x['g']in primary)and (not pat or re.search(pat,' '.join(x['alt']),re.I))]
 for x in out[:limit]:
  print(x['key'],x['g'],x['name'][:43],x.get('area'),x['v'],x['state'],''.join(q['platform']for q in x['obs']))
 return out

