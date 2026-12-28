from public import *
from urllib.parse import quote
def run(args):
 latest=0
 for n in args:
  k,q=n.split(':')
  assert re.fullmatch('[a-z0-9-]+',k)
  path=Path('raw/gsi/'+k+'.json')
  path.parent.mkdir(exist_ok=True)
  url='https://msearch.gsi.go.jp/address-search/AddressSearch?q='+quote(q)
  if path.exists():
   data=read(path);assert data['query']==q
  else:
   if latest>time.monotonic():time.sleep(latest-time.monotonic())
   latest=time.monotonic()+5.1
   try:
    r=httpx.get(url,timeout=20)
    if r.status_code!=200:
     print(k,r.status_code,flush=True)
     if r.status_code in (403,429,401):break
     continue
    data=dict(query=q,url=url,date=now()[:10],rows=r.json())
    write(path,data)
   except Exception as e:print(k,str(e)[:92]);continue
  print(k,[(row['properties']['title'],row['geometry']['coordinates'])for row in data['rows'][:4]],flush=True)
if __name__=='__main__':run(sys.argv[1:])
