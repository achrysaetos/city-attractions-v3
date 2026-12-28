import httpx,os,sys,json
from pathlib import Path
def query(city,box):
 source='https://overpass-api.de/api/interpreter'
 dest=Path(f'geo/parks_{city}.json')
 if dest.exists():return
 q=f'[out:json][timeout:45];(nwr["name"]["leisure"~"^(park|garden|nature_reserve)$"]({box});nwr["name"]["tourism"~"^(museum|attraction|gallery)$"]({box});nwr["name"]["amenity"~"^(library|place_of_worship)$"]({box}););out tags center;'
 try:
  r=httpx.get(source,params={'data':q},timeout=70)
  print(city,r.status_code,len(r.content),r.text[:75],flush=True)
  if r.status_code==200 and r.json().get('elements'):
   dest.write_bytes(r.content)
 except Exception as e:print('query error',str(e)[:140])
if __name__=='__main__':
 query('sz','22.42,113.72,22.89,114.65')
 if Path('geo/parks_sz.json').exists():query('bj','39.7,116.05,40.13,116.65')
