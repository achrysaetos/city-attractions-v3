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
def jp_cards(n):
 vals=cc(n,JPS)
 return [re.sub(r'(?<=[A-Za-z]) ([a-z])$',r'\1',re.sub(' •+$','',s))for s in vals]
jpit='//*[contains(@class,"itinerary__node__name")]'
def jpt(n,c,v,**kw):G(n,c,[s for s in jp_cards(n)],**kw)
def Kyo(i,c,stops,**kw):
 s=string(article(i))
 d=re.search(r'(\d{4})年(\d+)月(\d+)日 更新',s)
 if d:kw.setdefault("changed","-".join(t.zfill(2)for t in d.groups()))
 by=cc(i,'//*[contains(@class,"article-curator")]')
 if by:kw.setdefault("by",by[0])
 kw.setdefault("title",cc(i,"//h1")[0])
 G(i,c,stops,lang='ja',**kw)
def KO(i,c,stops,**kw):
 d=article(i)
 kw.setdefault("title",cc(i,"//h1")[0])
 published=d.xpath('//time/@datetime')
 if published:kw.setdefault("date",press(published[0]))
 if "Article Author" in string(d) or "About Our Content Partners" in string(d):
  authors=cc(i,"//h3[not(contains(@class,'scroll-mt'))]")
  if authors and len(authors[-1])<56:kw.setdefault('by',authors[-1])
 G(i,c,stops,**kw)
def fo(i):
 a=cc(i,'//*[@class="result-item-title"]')
 b=[v.replace('--','-') for v in cc(i,'//*[@class="result-item-address"]') if v]
 assert len(a)==len(b),(i,len(a),len(b))
 return list(zip(a,b))
def joined(i,parts,c,r='',**kw):
 data=[x for j in (i,*parts)for x in fo(j)]
 if r:data=[data[int(x)-1]for x in ids(r)]
 G(i,c,data,parts=parts,**kw)
def lfcols(i):
 terms=[]
 for v in article(i).xpath('//div[@class="airticle_box_info"]'):
  if not v.xpath('.//h3'):continue
  item=string(v.xpath('.//h3')[0]);address=next((string(e) for e in v.xpath('.//li')if re.match('(?:京都府|京都市|滋賀県|大阪府|〒)',string(e))),'')
  if 'この記事を' not in item:terms.append((item,address))
 return terms
def lfparts(i):
 base=idx()[str(i)][3]
 return [int(k) for k,r in idx().items()if r[3].startswith(base+'page/')]
def leaf(i,c,r='',swap={},more=(),**kw):
 d=article(i);parts=lfparts(i)+[j for n in more for j in [n]+lfparts(n)]
 data=[e for n in [i]+parts for e in lfcols(n)]
 if r:data=[data[int(j)-1]for j in ids(r)]
 if swap:data=[(swap.get(j,a),b) for j,(a,b) in enumerate(data,1)]
 dt=re.search(r"(202\d)\.(\d{1,2})\.(\d{1,2})",string(d)[:1150])
 if dt:kw.setdefault("date","-".join(v.zfill(2)for v in dt.groups()))
 kw.setdefault('title',cc(i,"//h2")[0])
 G(i,c,data,parts=parts,lang='ja',**kw)
def kybody(i):
 return ' '.join(cc(i,'//div[@class="article-content"]/div[not(contains(@class,"html")) and not(contains(@class,"toc"))]'))
def kyadr(i):
 return re.findall(r'(?:住所|場所)[ ：]+(.*?)(?=\s(?:電話|営業|定休|紹介|参考|詳しい|【|最寄り))',kybody(i))
def kh(i):
 return cc(i,'//div[@class="article-content"]//h2[not(contains(.,"口コミ"))]')
def kn(i,r=""):
 headings=kh(i)
 if r:headings=[headings[int(z)-1]for z in ids(r)]
 return [re.findall('[「『]([^」』]+)[」』]',s)[-1].strip() for s in headings]
def KJ(i,c,names,**kw):
 d=article(i)
 kw.setdefault('title',cc(i,'//*[@class="entry-title"]')[0])
 dates=[press(string(x).replace(" - ","-")) for x in d.xpath('//article//time')[:2]]
 if dates:kw.setdefault('date',dates[0])
 if len(dates)>1 and dates[1]>dates[0]:kw.setdefault('changed',dates[1])
 G(i,c,names,lang='ja',**kw)
def KS(i,c,names,**kw):
 s=string(article(i))
 dt=re.search(r"(20\d\d)年(\d+)月(\d+)日時点",s)
 if dt:kw.setdefault("changed","-".join(x.zfill(2)for x in dt.groups()))
 kw.setdefault("title",idx()[str(i)][6].split("｜そうだ")[0])
 G(i,c,names,lang="ja",**kw)
def rainfo(i):
 d=article(i);cities=[]
 for x in d.xpath('//h3|//dd[preceding-sibling::dt[1][.="住所"]]'):
  if x.tag=='h3':cities.append([string(x),''])
  elif cities:cities[-1][1]=string(x)
 return cities
def ksheads(i):
 a=[]
 for t in cc(i,'//main//h2|//main//h3|//main//h4|//main//h5'):
  if t and t not in a:a.append(t)
 return a
def kslabels(i):
 a=[]
 for s in ksheads(i):
  k=re.search("【([^】]+)】",s)
  if k:
   n=k[1].strip()
   if n not in a:a.append(n)
 return a
def ksg(i,c,r='',swap={},**kw):
 names=kslabels(i)
 if r:names=[names[int(j)-1]for j in ids(r)]
 KS(i,c,[swap.get(j,t)for j,t in enumerate(names,1)],**kw)
def kub(i):
 return list(dict.fromkeys(re.findall('【([^】]{1,37})】',string(article(i)))))
def kuf(i,c,r='',swap={},**kw):
 names=kub(i)
 if r:names=[names[int(j)-1]for j in ids(r)]
 KS(i,c,[swap.get(j,t)for j,t in enumerate(names,1)],**kw)
def khs(i,r='',split=''):
 a=ksheads(i)
 if r:a=[a[int(j)-1]for j in ids(r)]
 if split:a=[re.split(split,x)[0].strip()for x in a]
 return a
def hhheads(i,r=''):
 vals=cc(i,'//h2|//h3')
 return [vals[int(j)-1]for j in ids(r)] if r else vals
def hhad(i):
 return re.findall(r'(?<=Address )(.{1,121}?)(?= \[MAP\]| Access | Opening | Open | [Tt]el | Google Maps)',string(article(i)))
def KSW(i,c,stops,**kw):
 kw.setdefault('loc',re.findall(r'(?:住所|場所)：京都府(京都市[^ ]+)',string(article(i))))
 G(i,c,stops,lang='ja',**kw)
def RAG(i,c,names,**kw):
 dt=re.search(r'公開日[:：] ?(\d{4}/\d{2}/\d{2})',string(article(i)))
 if dt:kw.setdefault('date',dt[1].replace('/','-'))
 kw.setdefault('title',idx()[str(i)][6].split('【楽天トラベル】')[0].strip())
 G(i,c,names,lang='ja',**kw)
def rasel(i,c,r='',sw={},**kw):
 data=rainfo(i)
 if r:data=[data[int(j)-1] for j in ids(r)]
 RAG(i,c,[(sw.get(j,n),ad)for j,(n,ad)in enumerate(data,1)],**kw)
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
def HN(i,c,n,**kw):
 s=string(article(i))
 for k,v in [('記事公開日','date'),('記事更新日','changed')]:
  m=re.search(k+'：([0-9/]+)',s)
  if m:kw.setdefault(v,m[1].replace('/','-'))
 a=re.findall(r'((?:京都府)?京都市(?:右京|左京|上京|北|下京|中京|東山|南|西京|伏見|山科)区.{1,57}?) MAP',s)
 if i==559:a.insert(3,'京都側、トロッコ嵯峨駅')
 kw.setdefault('loc',a);kw.setdefault('title',idx()[str(i)][6].split(' - みちくさ')[0])
 G(i,c,n,lang='ja',**kw)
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
