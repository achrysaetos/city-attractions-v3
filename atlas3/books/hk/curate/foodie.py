import itertools
def foodie_stops(n):
 doc=article(n)
 for i,h in enumerate(doc.xpath('//article//h3'),1):
  label=compress(string(h))
  if not label or int(n)==113 and i==10:continue
  name=re.sub(r'^\d+\.\s*','',label)
  if int(n)==74 and 'under renovation' in name:continue
  if int(n)==80:name=name.split(' – ')[0]
  p=[compress(string(z)) for z in itertools.takewhile(lambda z:z.tag not in ('h3','hr'),h.itersiblings()) if z.tag=='p' and string(z)]
  addrs=[]
  for t in p:
   if len(t)>177 or re.search(r'HKD|[.!?]$',t):continue
   if not re.search(r'\d|multiple locations|Street|Road',t,re.I):continue
   if int(n)!=84 and ',' in t:t=t.split(',',1)[1].strip()
   if (int(n),i)==(113,2):name='Bushra'
   t=re.split(r',? *(?:(?:WhatsApp|Tel|Tel\.|Contact|telephone|phone) *)?(?:\+?852 *)?\d{4}[ -]?\d{4}|,? *[Ww]ebsite',t)[0]
   t=re.sub(r'\s+([,/])',r'\1',t).strip(', ')
   if 'multiple locations' in t.lower():t='Multiple locations'
   t=re.split(r',? *book here|, *(?:\d\s*){8}',t)[0].strip(', ')
   if t:addrs.append(t)
  yield name,' / '.join(addrs)
def foodie(n,**kw):
 author=string(article(n).xpath('//*[contains(@class,"author")]')[0]).removeprefix("By ")
 assert 2<=len(author)<=40,(n,author)
 G(n,'F',list(foodie_stops(n)),by=author,take=kw.pop('take',"All visible named entries and address lines"),note=kw.pop('note','') or "A multi-location listing is a brand lead only.",**kw)

omit('75','Publication index only.')
omit('84 85','Earlier restaurant roundups left aside in favour of recent lists.')
omit('114','Mixed feature centred on a temporary project.')
omit('76 90 95 97 100 104 106-107 110-111','Less distinctive for this search or already sampled in other specialist lists from the publisher.')
for _i in ids('71-73 77-83 86 88-89 91 93-94 96 99 101 105 108 112 115-117'):foodie(_i)
for _i in ids('87 98 102-103'):foodie(_i,note='The publisher skips a number. Only visible entries were recorded. Multiple locations indicate a brand lead.')
foodie(74,take='Twenty-one Thai restaurants, excluding the Wan Chai entry under renovation as of December 2026.')
foodie(113,take='All visible entries except the one marked temporarily closed',note='Entry 2 repeats the Lamees heading in error. The review and the address identify Bushra on Mody Road. Entry 6 covers Lamees.')
foodie(92,note='Includes chains and partial menus. Verify certification, menu and branch with the venue.')
def foodie_areas():
 hits=[];types=''
 for e in article(109).xpath('//article//h3'):
  name,purpose=re.sub(r'^\d+\.\s*','',string(e)).split(' – ')
  hits.append((name,purpose));types+='A'
  p=e.xpath('following-sibling::p[1]')[0]
  for entry in p.xpath('.//a'):
   hits.append((string(entry),name));types+='F'
 G(109,types,hits,by='Rubin Verebes',take="Culinary neighbourhoods and their linked dining suggestions",alt={next(i+1 for i,(x,t) in enumerate(hits)if x=='Chunking Mansions'):'Chungking Mansions'},note="Culinary nicknames are the writer’s shorthand. The article spells Chungking Mansions as Chunking Mansions.")
foodie_areas()
