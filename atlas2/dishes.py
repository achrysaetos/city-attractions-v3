from rank import *
def links(t):
 return list(dict.fromkeys(t.xpath('//a[contains(@href,"specialdishdetail")]/@href')))
def parse(t):
 p=nextjs(t)['initialState']
 src=links(t)
 rows=[]
 for a in p.get('dishDetailRest',[])+p.get('restList',[]):
  if not a.get('commentCount') or not a.get('commentScore'):continue
  rows.append(dict(**select(a,'poiId address name commentCount commentScore averagePrice'),foods=[b['name'] for b in a.get('foods',[]) if b.get('name')][:5],kind='r'))
 return dict(links=src,rows=rows)
def get(c,f):
 src=CTPATH+'yougourmet/specialdishlist/'+CT[c]+'.html'
 p=f.page('raw/ct/'+c+'/dish/main.json',src,parse,'dishessz' if c=='sz' else None)
 queue=p.get('links',[]);done=set()
 while queue and len(done)<28:
  a=queue.pop(0);n=re.search('/([0-9]+)(?:-p[0-9]+)?[.]html',a)
  if not n or n[1] in done:continue
  done.add(n[1])
  url=urllib.parse.urljoin(src,a)
  out=f.page('raw/ct/'+c+'/dish/'+n[1]+'.json',url,parse,'dishesone' if c=='sz' and n[1]=='7756077' else None)
  queue.extend(out.get('links',[]))
  print(c,len(done),n[1],len(out.get('rows',[])),flush=True)
def extra_dishes(c):
 seen={a['poiId'] for a in ct_rows(c,'r')+supplementary(c,'r')}
 rows=[]
 for p in sorted(Path('raw/ct/'+c+'/dish').glob('*.json')):
  obj=load(p)
  for a in obj['rows']:
   if a['poiId'] in seen:continue
   seen.add(a['poiId'])
   out=dict(a,catpage=obj['source'].split('?')[0],page=1004,date=obj['accessed'][:10])
   if qualifies(dict(v=out['commentCount'],r=out['commentScore']),c):rows.append(out)
 return rows
if __name__=='__main__':
 f=Fetch(3.2)
 for c in sys.argv[1:]:
  get(c,f);rows=extra_dishes(c)
  print(c,len(rows),[x['name'][:15] for x in rows][:20])
  ct_fetch_detail(c,rows,f)
