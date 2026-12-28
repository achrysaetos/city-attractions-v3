"""One public program, one review family. Index cards identify leads, then compare the unrounded display on individual pages and physical location."""
from moreprograms import *
from qc import Q,rx,rows,save,amend,loc
from functools import lru_cache
from collections import Counter

@lru_cache(None)
def queue(c):
 return {i:(k,x)for i,(k,x)in enumerate(candidates(c))}
def exact(c,i):
 k,x=queue(c)[i]
 path=Path(root/'raw/activities'/f'{k}.json')
 d=read(path);s=d['frompage']
 assert d['source'].rstrip('/').endswith('-'+k),d['source']
 mark=[m for m in d['marks']if 'Product'in m[0] or 'TouristTrip'in m[0]]
 assert len(mark)==1 and mark[0][1].strip().casefold()==d['name'].strip().casefold(),(k,mark,d['name'])
 phase=mark[0][2];assert phase['bestRating']==5 and phase['worstRating']==1,phase
 direct=phase['reviewCount']
 count=re.search(r'([0-9,]+) [Rr]eviews?',d.get('top',''))
 if count:assert int(count[1].replace(',',''))==direct,(k,count[1],direct)
 stars=list(dict.fromkeys(d.get('decimals')or re.findall(r'Reviews ([0-5][.][0-9])',s)))
 assert len(stars)==1,(k,stars)
 score=float(stars[0])
 assert x['versions']=={(score,direct)},(k,x['versions'],score,direct)
 owner=re.search('Supplied by (.+?)(?: Cancellation Policy| Frequently Asked|$)',s)
 return 'v'+k,d,owner[1][:71]if owner else '',score,direct,x
def review(c,text):
 v=[]
 for line in text.strip().splitlines():
  if not line:continue
  i,reason=line.split(' ',1)
  for unit in i.split(','):
   act,_,key=unit.partition('=')
   rid,x=queue(c)[int(act)]
   v.append([rid,act,key or '-',reason])
 listings={t[0]:t for t in rows(f'checks/{c}.program.tsv')}
 for r in v:listings[r[0]]=r
 q=queue(c)
 missing=[i for i,(k,x)in q.items()if (root/f'raw/activities/{k}.json').exists()and k not in listings]
 print(c,'manual',len(listings),'details left',missing)
 save(f'checks/{c}.program.tsv',sorted(listings.values(),key=lambda v:int(v[1])))
def require(c,i,action=''):
 try:k,d,owner,r,n,z=exact(c,i)
 except Exception as e:print(c,i,type(e),e);raise
 b=evaluate(c,'E',[dict(key=k,r=r,v=n)])
 assert b['band']and owner,(k,b)
 assert 'Meeting points' not in d['frompage'] and re.search('Meeting point |Departure Point ',d['frompage']),(k,'multiple starts')
 assert not re.search(r'\btickets?\b|\badmission\b',d['name'],re.I)
 print(c,i,k,owner,r,n,b['band'],d['name'][:48])
 return k,d,owner,r,n,z
def add(c,i,location,addr,notes,reason,extra='',explain='',suppress=''):
 key,d,owner,r,n,z=require(c,i)
 grade,eng,local,tag,why,tip=notes
 assert grade in ['22','21','12']and all(notes)
 if isinstance(location,str) and location.startswith('gsi-'):
  a=rx('raw/gsi/'+location[4:]+'.json')
  x,y=a['rows'][0]['geometry']['coordinates']
  proof=a['url'];note='The address published on the program page matches the Japanese address register at '+str(a['rows'][0]['properties']['title'])+'.'
 elif isinstance(location,str):
  a=Q(c)
  t=next(p for data in (a.rail,a.entry,a.poi,a.cross)for p in data if p[0]==location)
  y,x=t[1:3]
  proof='https://www.openstreetmap.org/'+{'n':'node','w':'way','r':'relation'}[t[0][0]]+'/'+t[0][1:]
  note=explain;assert note
 else:
  y,x,proof=location;note=explain;assert note
 assert proof.startswith('https://') and -90<y<90 and -180<x<180
 rec=dict(key=key,joint=key,source='Viator · program',platform='t',name=d['name'],native=''if local=='-'else local,cat=['Guided activity'],kind='v',r=r,v=n,url=d['source'],listpage=z['pages'][0],date=d['accessed'][:10],lat=y,lon=x,addr=addr,website=extra,operator=owner)
 path=root/'staging'/f'{c}.add.json'
 data=[a for a in read(path) if a['key']!=key]if path.exists()else []
 data.append(rec)
 write(path,data)
 amend(c,'pins',[[key,y,x,proof,note]])
 amend(c,'types',[[key,'E']])
 amend(c,'why',[[key,reason]])
 amend(c,'picks',[[key,'E',*notes,extra or '-']])
 dp=f'staging/{c}.discovery.tsv'
 discovery=[r0 for r0 in rows(dp)if r0[-1]!=key]
 discovery.append(['E',eng,d['source'],d['accessed'][:10],f'{owner} lists this specific program at {addr}. Confirmed a displayed rating of {r:.1f} from {n:,} on the 1 to 5 scale. The operator’s other offerings do not count.',key])
 discovery.append(['E',eng+' meeting point',proof,d['accessed'][:10],note,key])
 save(dp,discovery)
 if suppress:
  a=Q(c)
  a.drop(suppress,'The named activity has a separate score at a specific departure point. The broader provider does not get a second entry.')
 review(c,f'{i}={key} '+reason)
def test(cc):
 for c in cc:
  for i,(k,x) in queue(c).items():
   if not (root/'raw/activities'/f'{k}.json').exists():continue
   try:exact(c,i)
   except Exception as e:print(c,i,str(e)[:119])
if __name__=='__main__':test(sys.argv[1:]or names)

