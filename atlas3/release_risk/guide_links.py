from sample import *
from collections import defaultdict
import gzip
links=defaultdict(dict)
for c in cities:
 ks={o['key']:k for k,r in vis[c].items()if not any(z['type']=='t'for z in r['proof'])for o in r['proof']if o['key'][0]=='w'}
 for f in sorted((root.parent/'atlas2/raw/wl').glob(f'{c}*/*.json'))+sorted((root/'raw/ward').glob(c+'*.json')):
  d=load(f)
  for v in d.get('rows',[]):
   if v.get('tripadvisorRating')and v.get('tripadvisorNumRatings')and 'w'+str(v['id'])in ks:
    k=ks['w'+str(v['id'])];i=str(v['tripadvisorLocationId'])
    links[i][c,k]=(v['tripadvisorRating'],v['tripadvisorNumRatings'],str(f.relative_to(root.parent)),v['address'])
print('linked',len(links))
used=0
with open('guidelinks.tsv','w')as f:
 for base in ('japan/public','islands/cache','books','independent','china'):
  for p in (root/base).rglob('*.gz'):
   if p.stat().st_size>5e6:continue
   try:text=gzip.open(p,'rb').read()
   except:continue
   used+=1
   if b'tripadvisor'not in text and b'Tripadvisor'not in text:continue
   seen=set()
   for m in re.finditer(br'-d([0-9]{3,11})-',text):
    sid=m.group(1).decode()
    if sid in seen or sid not in links:continue
    seen.add(sid)
    for (c,k),(r,n,source,adr)in links[sid].items():
     print(c,k,vis[c][k]['name'],'t'+sid,r,n,str(p.relative_to(root)),source,' '.join(text[m.start()-50:m.end()+90].decode(errors='ignore').split()),sep='\t',file=f)
print('scanned',used)
