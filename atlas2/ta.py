from acquire import *
TABASE='https://www.tripadvisor.com/'
def parse_ta(t):
 entries={}
 for s in t.xpath('//script[@type="application/ld+json"]'):
  try:d=json.loads(s.text)
  except:continue
  if type(d)!=dict:continue
  if d.get('@type')=='CollectionPage':d=d['mainEntity']
  if d.get('@type')=='ItemList':
   for z in d.get('itemListElement') or []:
    q=z.get('item',{})
    if q:entries[q['name']]=q
 out=[]
 for n,q in entries.items():
  if q.get('@type')=='Restaurant' and q.get('url'):
   if not q.get('aggregateRating'):continue
   u=q['url'].split('?')[0];pid=int(re.search('-d([0-9]+)-',u)[1])
   cat=q.get('servesCuisine') or ''
   r=dict(id=pid,name=n,url=u,address=(q.get('address') or {}).get('streetAddress'),categories=cat.split(', ') if type(cat)==str else cat,rating=float(q['aggregateRating']['ratingValue']),numRatings=int(q['aggregateRating']['reviewCount']))
   r.update(select(q.get('geo') or {},'latitude longitude'))
   out.append(r)
 for a in t.xpath('//*[@data-automation="cardWrapper" or @data-automation="poiGalleryCard"]'):
  refs=a.xpath('descendant-or-self::a[starts-with(@href,"/Attraction_Review-")]')
  if not refs:continue
  ratings=a.xpath('.//*[@data-automation="bubbleRatingValue"]')
  reviews=a.xpath('.//*[@data-automation="bubbleReviewCount"]')
  if not ratings or not reviews:continue
  try:
   stars=float(ratings[0].text_content().strip())
   nv=int(re.sub(r'[^0-9]','',reviews[0].text_content()))
  except:continue
  n=next((v.text_content() for v in refs if v.text_content().strip()),'')
  if refs[0] is a:n=a.xpath('.//text()')[0]
  n=re.sub('^[0-9]+[.] +','',n.strip())
  u=urllib.parse.urljoin(TABASE,refs[0].get('href').split('?')[0])
  pid=int(re.search('-d([0-9]+)-',u)[1])
  texts=a.xpath('.//text()')
  try:ix=texts.index(reviews[0].text_content());cat=texts[ix+1]
  except:cat=''
  q=entries.get(n,{})
  rec=dict(id=pid,name=n,url=u,categories=cat.split(' • '),rating=stars,numRatings=nv)
  rec.update(select(q.get('geo') or {},'latitude longitude'))
  out.append(rec)
 return dict(title=t.xpath('//title')[0].text_content(),rows=out)
def ta_rows(city,mode):
 out={}
 for file in sorted(Path('raw/ta/'+city).glob(mode+'*.json')):
  obj=load(file)
  for r in obj['rows']:out.setdefault(r['id'],dict(r,catpage=obj['source'],date=obj['accessed'][:10],page=int(file.stem[1:])))
 return list(out.values())
TA={'sh':('308272','Shanghai'),'bj':('294212','Beijing'),'sz':('297415','Shenzhen_Guangdong')}
def ta_collect(city,mode,limit,fetch):
 num,slug=TA[city]
 stems={'s':'Attractions-g'+num+'-Activities-','r':'Restaurants-g'+num+'-'}
 existing={('s',0):'tash',('s',1):'ta2',('r',0):'shfo'}
 allids=set();empty=0
 for i in range(limit):
  page='oa'+str(i*30)+'-' if mode=='s' or i else ''
  url=TABASE+stems[mode]+page+slug+'.html'
  obj=fetch.page('raw/ta/'+city+'/'+mode+str(i+1).zfill(3)+'.json',url,parse_ta,existing.get((mode,i)) if city=='sh' else None)
  if not obj:continue
  xx=obj.get('rows',[])
  old=len(allids)
  allids.update([q['id'] for q in xx])
  empty=empty+1 if old==len(allids) else 0
  print(utc(),city,mode,i+1,len(xx),len(allids),sum(1 for a in xx if a.get('latitude')),str([q['name'][:22] for q in xx[:1]]),flush=True)
  if empty>=2:break
if __name__=='__main__':
 f=Fetch(4)
 for job in sys.argv[1:]:
  city,mode,num=job.split(':')
  ta_collect(city,mode,int(num),f)
