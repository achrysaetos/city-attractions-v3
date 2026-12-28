"""Read only existing public article snapshots to avoid duplicating requests.
Use from a city folder as 'PYTHONPATH=. python ../cache_pages.py file.tsv'.
Pass two columns (publication code and URL). Don't write the history during a fresh get.py batch."""
from pathlib import Path
import sys,os
sys.path.insert(0,str(Path.cwd()))
from get import *
def old_client(d,b):
 class Page:
  status_code=200
  charset_encoding='utf-8'
  headers={'content-type':'text/html'}
  url=d.get('final') or d['url']
  content=b
 class Offline:
  def get(self,u):return Page()
 return Offline()
def existing(f):
 catalog=json.loads((home.parent/'cache.json').read_text())
 seen={line[3]for line in history()}
 for r in rows(f):
  k,u=r[0],r[-1]
  if not u.startswith('https://')or '?'in u or u in seen or u not in catalog or stored(u).exists():continue
  assert re.fullmatch('[A-Z][A-Z0-9]+',k)
  x=Path(catalog[u])
  z=x.with_suffix('.json')
  if not z.exists():z=x.with_suffix('').with_suffix('.meta')
  d=json.loads(z.read_text())
  if d.get('error')or d.get('blocked') or d['url']!=u or 'html'not in (d.get('content_type')or d.get('ctype')or'').lower()or (d.get('code')or d.get('status'))!=200:continue
  if d.get('final')and hostname(u)!=hostname(d['final']):continue
  b=gzip.open(x,'rb').read(6700001)
  if len(b)<300:continue
  try:state,final,title,n=grab(old_client(d,b),u,k)
  except Exception:continue
  if state!='ok':continue
  line=[d['date'],key(u),k,u,state,final,title,n]
  save('log/requests.tsv',[line],True);save('log/reused.tsv',[line],True)
  seen.add(u);print(k,title[:58])
if __name__=='__main__':
 for f in sys.argv[1:]:existing(f)
