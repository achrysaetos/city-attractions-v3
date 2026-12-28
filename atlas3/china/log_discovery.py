from pathlib import Path
from query import *
from public import today
def metadata(c):
 return [v for p in sorted(Path('desk').glob(c+'*.json')) for u,s in json.loads(p.read_text()).items() if isinstance(s,dict) for v in s.get('links',[])]
def find(c,pattern):
 for u,n in dict(metadata(c)).items():
  if re.search(pattern,u+' '+n,re.I):print(u,n)
def append(c,lines,date=None):
 p=Path(c+'.discovery.tsv')
 urls=dict(metadata(c))
 rows=(p.read_text().splitlines() if p.exists() else [])
 for line in lines.splitlines():
  if not line.strip():continue
  cat,name,url,detail,keys=line.split('|')
  if not url.startswith('https://'):
   us=list(set(u.replace('http://','https://') for u in urls if url in u and u.startswith(('http://','https://'))))
   if len(us)!=1:raise TypeError((url,us))
   url=us[0]
  if not keys:keys='-'
  if keys!='-':
   for k in keys.split():
    if record(c,k) is None: print('Check key',k)
  assert not any(t in detail for t in [':',';','\t'])
  row='\t'.join([cat,name,url,date or today(),detail,keys])
  if row not in rows:rows.append(row)
 p.write_text('\n'.join(rows)+'\n')
if __name__=='__main__':append(sys.argv[1],sys.stdin.read(),sys.argv[2] if len(sys.argv)>2 else None)
