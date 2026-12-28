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
ITU='//article/div[contains(@class,"entry-content")]//ul[not(ancestor::ul)]'
def itentries(i,spec='1'):
 ul=article(i).xpath(ITU)
 for q in ids(spec):
  for x in ul[int(q)-1].xpath('./li'):
   links=x.xpath('.//a')
   yield int(q),string(links[0])if links else string(x)[:30],string(x),[string(a)for a in links[1:]]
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
TOC='//*[@id="tmp_contents"]'
def TO(i,c,names,**kw):
 date=cc(i,'//*[@id="tmp_custom_update"]')
 if date:
  a=re.search(r"([A-Za-z]+) (\d{1,2}), (\d{4})",date[0])
  if a:kw.setdefault('changed',datetime.datetime.strptime(' '.join(a.groups()),'%B %d %Y').strftime('%Y-%m-%d'))
 t=idx()[str(i)][6].split(' | The Official')[0].strip()
 kw.setdefault('title',t)
 kw.setdefault('take','Featured places in the text, excluding directions, lodging and related-article links.')
 G(i,c,names,**kw)
def fo(i):
 a=cc(i,'//*[@class="result-item-title"]')
 b=[v.replace('--','-') for v in cc(i,'//*[@class="result-item-address"]') if v]
 assert len(a)==len(b),(i,len(a),len(b))
 return list(zip(a,b))
def joined(i,parts,c,r='',swap={},**kw):
 data=[x for j in (i,*parts)for x in fo(j)]
 if r:data=[data[int(x)-1]for x in ids(r)]
 G(i,c,[(swap.get(n,k),a)for n,(k,a)in enumerate(data,1)],parts=parts,**kw)
def jp_cards(n):
 vals=cc(n,JPS)
 return [re.sub(r'(?<=[A-Za-z0-9]) ([a-z0-9])$',r'\1',re.sub(' •+$','',s))for s in vals]
jpit='//*[contains(@class,"itinerary__node__name")]'
STBODY='//*[@class="articleBody articleSection"]'
STCARDS=STBODY+'//*[@class="importCard importCard--spots"]'
def stmeta(i):
 h=cc(i,'//h1')
 title=idx()[str(i)][6].split('｜さんたつ')[0]
 if h and len(h[0])>8 and len(h[0])<144:title=h[0]
 date=re.search(r'(更新日|公開日)[:： ]*(20\d\d)\.(\d{1,2})\.(\d{1,2})',string(article(i))[:1100])
 d=dict(title=title,lang='ja')
 if date:d['changed' if date[1]=='更新日'else 'date']='-'.join(x.zfill(2)for x in date.group(2,3,4))
 return d
def sttitle(x):
 z=string(x.xpath('.//*[@class="importCardInfoTitle"]')[0]).split('【')[0].strip()
 z=re.sub(r'（[ぁ-ゖァ-ヶー・/ 　ゃゔ＆]+）$','',z)
 return z
def stpairs(i):
 a=[]
 for el in article(i).xpath(STCARDS):
  n=sttitle(el)
  desc=' '.join(string(x)for x in el.xpath('.//*[contains(@class,"importCardInfoDescription")]'))
  adr=re.search(r'住所：(.+?)(?=／|営業時間|定休日|アクセス|$)',desc)
  a.append((n,adr[1].strip()if adr else ''))
 return a
def stg(i,c='F',r='',swap={},loc={},**kw):
 vals=stpairs(i)
 if r:vals=[vals[int(j)-1]for j in ids(r)]
 vals=[(swap.get(j,x),loc.get(j,a))for j,(x,a)in enumerate(vals,1)]
 G(i,c,vals,**(stmeta(i)|kw))
trlists={281:'2-10',295:'2-5 7',307:'3-6',319:'3-7 11-12',330:'3-9 13',341:'3-7 9-10',349:'3-5',357:'2-4 6-7 11-12',365:'2-5',372:'2-5 7-8 12-13',379:'2-4 6-7 9-10',386:'2-3 5-9 13-16',392:'3-8 12-13',396:'2-5 7 11-12',480:'2-5 7 15',468:'2',470:'2',464:'1-2',473:'1-8 10-12',477:'1-3',478:'1-3'}
def trvals(i):
 arr=[]
 for j,n,d,links in itentries(i,trlists.get(i,'1')):
  k=re.match(r'(.+?)\s*,?\s*\(([^;)]+)',d)
  if i in range(461,480)and i!=469:
   name,loc=k[1].rstrip(' ,'),k[2].strip()
   if name=='Entrance to Swan Lake Pub Edo.':name,loc='Swan Lake Pub Edo','Yaesu'
   if name=='Asakusa Beer Kobo':loc='Asakusa'
  elif i in [281,469]:name,loc=n,''
  else:name,loc=(k[1].strip() if k and len(k[1])<55 and len(k[1])<=len(n)+13 else n),''
  arr.append((name,loc))
 return arr
def tr(i,c='F',r='',swap={},loc={},**kw):
 vals=trvals(i)
 if r:vals=[vals[int(j)-1] for j in ids(r)]
 if type(loc)==list:loc=dict(enumerate(loc,1))
 kw.setdefault('take','Named selections in the main editorial lists. No accommodation or booking links. The publisher reuses some summaries in related guides.')
 G(i,c,[(swap.get(j,n),loc.get(j,a))for j,(n,a)in enumerate(vals,1)],**kw)
def jlchart(i):
 d=article(i);series=[]
 for e,s in zip(d.xpath('//li[starts-with(normalize-space(.),"Address")]'),jladd(i)):
  parent=e.getparent().getparent().getparent()
  labs=[string(x)for x in parent.xpath('./div') if not x.get('class')or x.get('class')=='l-space-b-S'] 
  if labs: series.append((labs[0],s,labs[1]if len(labs)>1 else ''))
  else:series.append(('',s,''))
 return series
def jlsel(i,c,r='',sw={},**kw):
 vals=jlchart(i)
 if r:vals=[vals[int(j)-1]for j in ids(r)]
 pairs=[(sw.get(j,n),a)for j,(n,a,x)in enumerate(vals,1)]
 alt={j:x for j,(n,a,x)in enumerate(vals,1)if x and len(x)<91 and not re.search(r'\b(?:View|Details|Reservation|Address|Open)\b|口コミ|レビュー',x)}
 kw.setdefault('alt',alt)
 JL(i,c,pairs,**kw)
def hanmeta(i):
 s=string(article(i));a=re.search(r'text_([^|]{2,77}?) Share',s)
 dates=re.search(r'(?:TRAVEL|LEARN|FOOD|CULTURE|LIFE|HEALTH|HANAKO|TRIP|SUSTAINABLE|EXPERIENCE|LIFESTYLE) (20\d\d\.\d\d\.\d\d)',s[:2401])
 d=dict(lang='ja',title=idx()[str(i)][6].split(' | Hanako')[0])
 if a:d['by']=a[1]
 if dates:d['date']=dates[1].replace('.','-')
 return d
def hanadr(i):
 return re.findall(r'住所：\s*((?:京都府|東京都)[^。]{1,86}?) (?:TEL：|電話：|電話番号：|営業時間：|定休日：|Instagram：|アクセス：|開館時間：)',string(article(i)))
def hana(i,c,n,**kw):
 meta=hanmeta(i)
 kw.setdefault('loc',hanadr(i))
 G(i,c,n,**(meta|kw))
TCBASE='//div[@class="entry-content"]'
def tcinfo(i):
 v=[]
 for sec in article(i).xpath(TCBASE+'//section[contains(@class,"inline-place")]'):
  add=sec.xpath('.//*[contains(@class,"__table__info-item") and contains(.,"Address")]')
  if not add:continue
  n=string(sec).split(' Address:')[0].strip()
  a=string(add[0]).split('Address:')[-1].strip().removesuffix('Japan').rstrip(', ')
  v.append((n,a))
 return v
def tcloc(i,spec,loc={}):
 s=tcinfo(i)
 return loc|{j:a for j,(n,a)in zip([int(x)for x in ids(spec)],s)if j}
def TC(i,c,names,**kw):
 kw.setdefault('take','Named editorial recommendations in the article body. Excludes booking links, lodging and related stories.')
 JE(i,c,names,**kw)
def stmore(i,c,extras,**kw):
 vals=stpairs(i)+extras
 G(i,c,vals,**(stmeta(i)|kw))
