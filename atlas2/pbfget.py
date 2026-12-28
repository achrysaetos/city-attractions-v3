from acquire import *
urls={c:f'https://download.geofabrik.de/asia/china/{n}/{n}-latest.osm.pbf' for c,n in {'sh':'shanghai','bj':'beijing','sz':'guangdong','hk':'hong-kong'}.items()}
urls['tw']='https://download.geofabrik.de/asia/taiwan/taiwan-latest.osm.pbf'
for c,a in [('ty','Tokyo'),('sg','Singapore')]:
 urls[c]=f'https://download.bbbike.org/osm/bbbike/{a}/{a}.osm.pbf'
urls['kn']='https://download.geofabrik.de/asia/japan/kansai/kansai-latest.osm.pbf'
urls['ka']='https://download.geofabrik.de/asia/japan/kanto/kanto-latest.osm.pbf'
urls['ms']='https://download.geofabrik.de/asia/malaysia-singapore-brunei/malaysia-singapore-brunei-latest.osm.pbf'
def get(c):
 path=Path('geo/'+c+'.osm.pbf'); src=urls[c]
 if path.exists():return
 try:
  with httpx.stream('GET',src,timeout=90,follow_redirects=True) as r:
   print('response',utc(),c,r.status_code,r.headers.get('content-length'),r.headers.get('last-modified'),r.headers.get('content-type'),str(r.url).split('?')[0][:140],flush=True)
   if r.status_code!=200:return
   with path.with_suffix('.part').open('wb') as f:
    for b in r.iter_bytes(65536):f.write(b)
   sz=path.with_suffix('.part').stat().st_size
   if sz<10000:return
   hd=path.with_suffix('.part').open('rb').read(128)
   if b'OSMHeader' not in hd:print('skipped non-pbf');return
   path.with_suffix('.part').rename(path)
   print(utc(),c,'saved',sz,flush=True)
 except Exception as e:print(c,str(e)[:180],flush=True)
if __name__=='__main__':
 for c in sys.argv[1:]:get(c)
