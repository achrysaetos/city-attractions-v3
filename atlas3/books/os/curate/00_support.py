from extract import cc
CUD='//div[contains(@class,"article-main-container")]'
CH=CUD+'//h2'
JPA='//*[@id="section_main_content"]'
JPS=JPA+'//*[contains(@class,"spot_list__spot__name")]'
MAC='//main//div[contains(@class,"article_content")]'
MAD=MAC+'//h2|'+MAC+'//h3'
def Ad(n,pairs=None):
 addresses=[re.split(r'\s+(?:Official|Access|Admission Fee|Google Map|Price|Hours|Open|Nearest|Opening|Tel|Map|Contact|Web|Phone|Reservations?)',s.split(':',1)[1])[0] for s in cc(n,'//main//p[starts-with(.,"Address") or contains(.,"Address:") or contains(.,"Address :")]') if ':' in s]
 return {i:addresses[j] for j,i in enumerate(pairs or range(1,len(addresses)+1)) if i}
def MA(n,c,names,**kwargs):
 times=article(n).xpath('//main//time/@datetime')
 if not times:times=article(n).xpath('//time/@datetime')
 if times:kwargs.setdefault('date',press(times[0]))
 writers=cc(n,'//main//*[contains(@class,"article-detail-writer-link")]')
 if writers and len(writers[0])<70:kwargs.setdefault('by',writers[0])
 G(n,c,names,**kwargs)
def wd(n,c,r='',**kw):
 cards=article(n).xpath('//b[contains(.,"Address")]/..')
 pairs=[]
 for el in cards:
  h=el.xpath('.//h3')
  if not h:continue
  ad=re.split(r' Telephone:| Open| Website:| Tel:| Admission',string(el).split('Address:',1)[1],1)[0].strip(' ,.').replace(', ,',',')
  pairs.append((string(h[0]),ad))
 if r:pairs=[pairs[int(i)-1]for i in ids(r)]
 G(n,c,pairs,**kw)
OOP='//article//div[contains(@class,"td-post-content ")]//p'
OOH='//article//h2'
def ooad(n):
 return [re.split(r'\s*[.。]\s*(?:Open|Tel|Close|Website|Instagram|Nearest|\d{2}-|Hours|Facebook|Google|Dogs|Web)|\s\d{3}-\d{4}|[.／\s]+(?:Tel|Hours|Phone):',re.sub(r'^(?:\[ Map \]|(?:Google )?Map:|Address:)\s*','',s))[0].strip(' .，,') for s in cc(n,OOP)if s.startswith(('[ Map ]','Map:','Address:','Google Map:'))]
def oslist(i):
 return [(string(e.xpath('.//tr')[0]).removeprefix('店舗名 '),string(e.xpath('.//tr[contains(.,"住所")]')[0]).removeprefix('住所 ').removesuffix(' Googleマップ'))for e in article(i).xpath('//article//table[.//tr[contains(.,"住所")]]')]
def osaka(i,count,types='F',r='',note='',take='',by='',**kw):
 raw=oslist(i)
 def published_after(label):
  m=re.search(label+r'：\s*(\d{4})年(\d+)月(\d+)日',string(article(i).xpath('//article')[0])[:200]);return "-".join(x.zfill(2) for x in m.groups())if m else ""
 x=article(i).xpath('//article//*[contains(text(),"この記事を書いている人")]/following::h3[1]')
 by=by or (string(x[0]) if x and len(string(x[0]))<=30 else '')
 for j,v in kw.pop("swap",{}).items():raw[j-1]=(v,raw[j-1][1])
 s=raw[:count] if not r else [raw[int(x)-1]for x in ids(r)]
 assert len(s)==count and not any(re.search(r'(?<![A-Z])PR(?![A-Z])|閉店|広告',v) for v,w in s), (i,s)
 if not take:take="Named entries in article order. Previously listed or promotional cards excluded."
 ad=' The article discloses affiliate links.' if 'アフィリエイト' in string(article(i))else ''
 G(i,types,s,lang='ja',date=published_after('公開日'),changed=published_after('更新日'),by=by,title=idx()[str(i)][6].split(' ｜')[0],note=(note+ad).strip(),take=take,**kw)
ITU='//article/div[contains(@class,"entry-content")]//ul[not(ancestor::ul)]'
def itentries(i,spec='1'):
 ul=article(i).xpath(ITU)
 for q in ids(spec):
  for x in ul[int(q)-1].xpath('./li'):
   links=x.xpath('.//a')
   yield int(q),string(links[0])if links else string(x)[:30],string(x),[string(a)for a in links[1:]]
def itfood(i,t='F',r='',tier='Guide',note='',**kw):
 z=list(itentries(i))
 if r:z=[z[int(j)-1]for j in ids(r)]
 arr=[(x,ad[0]if ad else '')for _,x,s,ad in z]
 G(i,t,arr,tier=tier,take="Named city restaurants in the list. Geographic detail follows the guide’s headings.",note=note,**kw)
def itdistrict(i,groups,loc,r='',swap={},place={},note=""):
 pairs=[];categories=''
 for sec,ts in groups.items():
  el=list(itentries(i,str(sec)))
  types=ts*len(el)if len(ts)==1 else ts
  assert len(types)==len(el),(i,sec,el)
  for j,(no,n,desc,a)in enumerate(el,1):
   if types[j-1]=='-':continue
   n=swap.get((no,j),n)
   for key in n.split(" / ") if "LINKS UMEDA" in n else [n]:
    pairs.append((key,place.get((no,j),loc)));categories+=types[j-1]
 G(i,categories,pairs,take="Named city attractions, restaurants, shops and nightlife. Accommodation and transit excluded.",note=note)
def fod(n,c='',r='',swap={},**kw):
 names=cc(n,'//*[@class="result-item-title"]')
 add=[s.replace('--','-')for s in cc(n,'//*[@class="result-item-address"]')if s]
 assert len(names)==len(add),(n,names,add)
 entries=list(zip(names,add))
 if r:entries=[entries[int(j)-1]for j in ids(r)]
 arr=[(swap.get(i,x),a)for i,(x,a)in enumerate(entries,1)]
 G(n,c,arr,**kw)
def jladd(n):
 return [s.removeprefix("Address ").removesuffix(" View Map")for s in cc(n,'//li[starts-with(normalize-space(.),"Address")]')]
def JL(n,c,names,**kw):
 d=string(article(n))[:11000]
 for pat,field in [('Last updated','changed'),('Date published|Date Published|Published','date')]:
  x=re.search(r'(?:'+pat+r'):\s*(\d{1,2} [A-Za-z]+ 20\d{2})',d)
  if x:kw.setdefault(field,datetime.datetime.strptime(x[1],'%d %B %Y').strftime('%Y-%m-%d'))
 G(n,c,names,**kw)
def jeinfo(n):
 opts=cc(n,'//*[contains(@class,"meta")or contains(@class,"post-date")]')
 for v in opts:
  h=re.search(r'([A-Z][a-z]+) (\d\d?)(?:st|nd|rd|th), (\d{4}) \| ([^|]{2,58})$',v)
  if h:return {"date":datetime.datetime.strptime(' '.join(h.group(1,2,3)),'%B %d %Y').strftime('%Y-%m-%d'),"by":h[4].strip()}
 return {}
def JE(n,c,names,**kw):
 G(n,c,names,**(jeinfo(n)|kw))
def jefields(n):
 s=string(article(n).xpath('//div[@class="entry-content"]')[0]);return [re.split(r'(?:Phone|Hours|Website|Google Map|Email|Facebook|Open|Opening hours|Admission|Web|Read more|Price):? ',t)[0].strip().strip('|')for t in s.split(' Address: ')[1:]]
def OM(n,c,names,**kw):
 title=cc(n,'//h1')[0];kw.setdefault('title',title)
 h=re.search(r'Written by:\s*(.{1,24}?[）)])',string(article(n)))
 if h:kw.setdefault('by',h[1])
 G(n,c,names,**kw)
def OC(i,t,stops=None,**kw):
 a=string(article(i).xpath('//article')[0])
 m=re.search(r'投稿日：\s*(\d{4}/\d\d/\d\d)\s*更新日：\s*(\d{4}/\d\d/\d\d)',a)
 if not stops:stops=a[m.end():].split('ルート詳細')[0].strip().split('→')
 G(i,t,stops,date=m[1].replace('/','-'),changed=m[2].replace('/','-'),lang='ja',take=kw.pop('take','Main stops on the ward walk.'),**kw)
def JW(i,c,names,**kw):
 d=article(i)
 for el in d.xpath('//main//time[@datetime]'):
  if 'Published' in string(el):kw.setdefault('date',press(el.get('datetime')))
  elif 'updated' in string(el):kw.setdefault('changed',press(el.get('datetime')))
 by=cc(i,'//main//time[1]/../../a')
 if by:kw.setdefault("by",by[0])
 if "affiliate links" in string(d.xpath('//main')[0]):kw["note"]=(kw.get("note","")+" Affiliate links disclosed.").strip()
 G(i,c,names,**kw)
def jwn(i):
 return [re.sub(r'^\d+\. ','',s)for s in cc(i,'//main//h2')if re.match(r'^\d+\. ',s)]
def jwfood(i,jp='',r='',**kw):
 t=string(article(i).xpath('//main')[0])
 add=re.findall(r"Hide Information Access (.{0,118}?)(?: Genre| Business| Price| Official| [A-Z]+ \d{2})",t) if i==436 else re.findall(r"Access: (.*?)(?:Business |Hours|Map:|Time|Price|\d{1,2}:)",t)
 names=jwn(i)
 assert len(names)==len(add),(i,len(names),len(add))
 rows=[(x,ad)for x,ad in zip(names,add)]
 if r:rows=[rows[int(k)-1]for k in ids(r)]
 if jp:
  vals=terms(jp)
  assert len(vals)==len(rows),(i,vals,rows)
  kw['alt']={k:s for k,s in enumerate(vals,1)if s!='~'}
 JW(i,"F",rows,**kw)
def hhadd(n):
 return [string(x.getparent()).removeprefix("Address ").removesuffix(" [MAP]")for x in article(n).xpath('//*[text()="Address"]')]
def HH(n,c,stops,**kw):
 t=string(article(n))
 m=re.search(r'TOP > [A-Z]+ > [A-Z]+ (.{5,200}?) (20\d\d/\d\d/\d\d) ',t)
 if m:
  kw.setdefault("title",m[1]);kw.setdefault("date",m[2].replace('/','-'))
 x=re.search(r'About the author ([A-Za-z-]+) ',t)
 if x:kw.setdefault("by",x[1])
 kw["note"]=(kw.get("note","")+" Railway group editorial. Some businesses lease space in associated complexes.").strip()
 G(n,c,stops,**kw)
