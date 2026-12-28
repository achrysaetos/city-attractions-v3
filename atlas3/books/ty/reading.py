from inspect_sources import *
from functools import lru_cache
paths=dict(CU='//div[contains(@class,"article-main-container")]',JP='//*[@id="section_main_content"]|//section[.//*[@class="itinerary__node__name"]]',MA='//main//div[contains(@class,"article_content")]',JA='//*[@id="anchor_1"]',TR='//article/div[contains(@class,"entry-content")]',IT='//article/div[contains(@class,"entry-content")]',OO='//article//div[contains(@class,"td-post-content ")]',TC='//div[@class="entry-content"]',OS='//article',OC='//article')
def tag(i):return idx()[str(i)][2]
@lru_cache
def zone(i,path=''):
 a=article(i)
 for q in [path,paths.get(tag(i)),'//main//article|//article|//main','//body']:
  if q and (d:=a.xpath(q)):
   return max(d,key=lambda x:len(string(x)))
def txt(i,path=''):return string(zone(i,path))
def cap(i,path='',maxlen=430):
 s=txt(i,path)
 print(i,len(s),proper(s)[:maxlen])
def headers(seq,s='.//h2|.//h3|.//h4',lim=50,maxlen=58):
 for i in idlist(seq):
  a=zone(i)
  print(i,tag(i),len(string(a)),idx()[i][6][:29], ' / '.join(str(x+1)+' '+string(t)[:maxlen] for x,t in enumerate(a.xpath(s)[:lim]) if string(t)))
def clauses(seq,search='.',s='.//p',limit=19,width=75):
 for i in idlist(seq):
  arr=[(x+1,string(t))for x,t in enumerate(zone(i).xpath(s))if re.search(search,string(t),re.I)and len(string(t))>2]
  print(i,len(arr),' / '.join(str(x)+' '+st[:width]for x,st in arr[:limit]))
def terms_at(seq,pat,width=64,limit=8):
 for i in idlist(seq):
  t=txt(i)
  print(i,' | '.join(t[max(z.start()-width,0):z.end()+width]for z in list(re.finditer(pat,t,re.I))[:limit]))
def dates(seq):
 for i in idlist(seq):
  s=source(i);print(i,s["published"],s["modified"],s["byline"][:40],s["title"][:80]);del GUIDES[i]
def extra(seq):
 for i in idlist(seq):
  t=txt(i);print(i,' | '.join(t[max(z.start()-18,0):z.end()+35]for z in re.finditer(r"(?i)permanent(?:ly)? closed|\b(?:closed down|has closed|relocated|no longer|has moved|sponsored by|sponsored (?:article|post)|in partnership|produced with|not recommended|shut down|temporarily closed|paid for by|waste of time)\b|閉店|閉業|休業|閉館|移転|[【\[]PR[】\]]|タイアップ|取材協力|[本当]記事は.*提供|プロモーション|有料広告",t)))
def pending(seq='',p=''):
 have=({int(x['guide'][1:])for x in loadcsv("work/guides.csv")}|{int(t[0]) for t in rows("work/exclude.tsv")}) if Path("work/guides.csv").exists() else set()
 for i in idlist(seq,p):
  if int(i)not in have: print(i,tag(i),idx()[i][6][:63])
def itwords(spec):
 for i in idlist(spec):
  t=' '.join(cc(i,'//article/div[contains(@class,"entry-content")]/p'))
  t=t.split('For all the essentials')[0].split('See these places')[0]
  z=re.findall(r'(?<![.!?] )\b(?:[A-Z][\w\’\'-]+(?:\s(?:de|the|in|of|no|and|&|at|to|for))? ?)+|[ぁ-ゞ一-龥ァ-ヿ]{2,}',t)
  print(i,' | '.join(dict.fromkeys(s.strip()for s in z if len(s.strip())>2 and 'Osaka'!=s.strip()))[:1250])
def fast(seq,lim=37,w=42):
 for i in idlist(seq):
  tagname=tag(i);x=zone(i)
  h='.//h2|.//h3'
  if tagname in {"CU","JE"}:h='.//h2'
  rows1=([s for s,ad in oslist(i)]if tagname=='OS' else [string(el)for el in x.xpath(h)])
  if tagname=='CU':rows1=[s for s in rows1 if not s.startswith(('The Best Trips','The Best Luxury','15 of the','Tokyo to','How to Stay','5 Accessible'))]
  if tagname=='FO':rows1=cc(i,'//*[@class="result-item-title"]')
  bits=[]
  for j,v in enumerate(rows1[:lim],1):
   if not v or v.startswith(('Read also','Related Articles','Related Posts','Recommended','Popular Tours','Inspiration for','Report Error')):continue
   bits.append(str(j)+re.sub(r'^[\d\.]+\s*','',v)[:w])
  s=string(x)
  risk=re.findall(r"(?i)permanent(?:ly)? closed|\b(?:closed down|has closed|relocated|no longer|has moved|sponsored by|sponsored (?:article|post)|in partnership|produced with|not recommended|shut down|temporarily closed|paid for by|waste of time|closed\s*(?:\(|\d/))\b|閉店|閉業|閉館|移転|[【\[]PR[】\]]|タイアップ|取材協力|プロモーション|有料広告",s)
  g=source(i);print(i,tagname,g['published']or g['modified'],len(s),','.join(dict.fromkeys(risk)),g["title"][:32], ' / '.join(bits));del GUIDES[i]
def pwords(spec,n=560,selector='.//p'):
 for i in idlist(spec):
  t=' '.join(string(x) for x in zone(i).xpath(selector))if selector else txt(i)
  t=re.split('Spots Introduced|Author [A-Z]|Book Osaka Tours Here',t)[0]
  words=re.findall(r'(?<![.!?] )\b[A-Z][\w\’\'-]+(?:\s(?:of the|de|the|in|of|no|and|&|at|to|for))?(?:\s[A-Z][\w\’\'-]+){0,5}',t)
  print(i,' | '.join(dict.fromkeys(s for s in words if len(s)>4 and 'Osaka'!=s and not s in {'Japanese','Read also','Google Map','Official Website','Japan','Station','United States','Japan Travel','Culture Trip','English','Tour Osaka','Book Osaka Tours Here','Namba Station'}))[:n])
paths["TO"]='//*[@id="tmp_contents"]'
def ToBody(i):
 t=zone(i)
 paras=' '.join(string(x) for x in t.xpath('.//p|.//li[not(.//p)]|.//h2|.//h3|.//h4') if string(x))
 return re.split(r' Keywords\b| Related Stories\b| Reference Link\b',re.sub(r'How to Get There .+?(?:From Tokyo Station:.*?(?:minutes|hours?)\.)',' ',paras,flags=re.I))[0]
def toread(seq,maxlen=850):
 for i in idlist(seq,"TO"):
  s=ToBody(i)
  names=re.findall(r"(?<![.!?] )\b(?:[A-Z0-9][\w’'~:!\-]+(?:\s(?:and|&|at|of the|of|de|Street|near|the|no|in|to))?\s?){1,6}|[A-Za-z]+[\-][A-Z][A-Za-z]+|[\u3041-\u9fff]{2,}",s)
  names=[n.strip() for n in names if not any(k in n for k in ['Tokyo Station','Tokyo Travel','From Haneda','From Narita','Shinjuku Station','Tokyo Metro','JR Line','From Tokyo','Japanese','How to','How To','Special Rapid','Line','Information','Japan','Tips','Tokyo and','Tokyo’s','Tokyo in','Tokyo in','General','See also','Tokyo','Google','Mt. Fuji','Island Area']if (k!="Tokyo" or n.strip()in ['Tokyo','Tokyo’s','Tokyo and']))]
  d=cc(i,'//*[@id="tmp_custom_update"]')
  print(i,' '.join(d)[:28],len(s),' | '.join(dict.fromkeys(n for n in names if len(n)>2))[:maxlen])
  h=re.finditer(r'\b(?:closed|closing|relocated|renovation|no longer|suspended|restriction|require|booking|prohibit|advance|only available|reservations|under construction|permission|private property|reopen|sold out|forbidden|not permitted|dismantled)\w*\b',s,re.I)
  caution=' | '.join(s[max(0,w.start()-37):w.end()+40] for w in list(h)[:6])
  if caution: print('!',caution)
def tofocus(spec,limit=710,skip=0):
 for i in idlist(spec,"TO"):
  t=txt(i).split("Keywords")[0].split("Reference Link")[0].split('Related Stories')[0]
  t=re.sub(r'How to [Gg]et [Tt]here.*?(?:From Tokyo Station:.*?(?:(?:\d+ )?minutes|hours?)\.)',' ',t,flags=re.I)
  t=re.sub(r'\b(?:Haneda Airport|Narita Airport): .{0,92}?minutes\.','',t)
  t=t.replace("Mt. ","Mt ").replace("U.S.","US")
  names=re.findall(r"\b[A-Z][\w’'~:\-]*(?:(?:\s(?:and|&|at|of|no|de|the))? (?:[A-Z][\w’'~:!\-]*|109)){0,6}",t)
  ign='How The A An And With For From As To What Visit Spend Enjoy Check This Take During Enjoy While Another Located Use General Information Tips Travel Opening Walk How Convenience There Regardless One River Japan Time So Fall Here Many Monday More Before In It Park Japanese Visit This Day After You Where Just See If But Experience Tokyo Recommended Some Most They New Travel Shinjuku Line Families Shibuya Station North South East West Other Besides Monday Many Hours For On If Most Your Some Tours Read At It Like Not Nearby Sunday About Edo Around Map Transportation Things Other'.split()
  z='|'.join(dict.fromkeys(q for q in names if len(q)>2 and q not in ign and not re.search(r'Get There|How To|Travel time| Airport:| Station$|\bLine$|[Gg]ardens in|[Mm]useums in|Find Out|Shopping in|From ',q)))
  print(i,len(t),z[skip:limit])
def tog(spec):
 for i in idlist(spec,'TO'):
  print(i,'/'.join(x[:68]for x in cc(i,'//*[@id="tmp_contents"]//a')if len(x)>3 and not re.match('http|.*in .* Area|See|Find out',x,re.I))[:370])
def tofull(i):
 t=txt(i).split("Keywords")[0].split("Reference Link")[0].split('Related Stories')[0]
 t=t.replace("Mt. ","Mt ").replace("U.S.","US")
 for node in zone(i).xpath(".//h2|.//h3"):
  if re.match("How [Tt]o [Gg]et [Tt]here",string(node)):
   seq=node.xpath("following::h2|following::h3")
   if seq and string(seq[0]) in t:
    stop=string(seq[0])
    early=t.find(string(node))
    late=t.find(stop,early+6)
    if early>=0 and late>early:t=t[:early]+t[late:]
 return t
def toshow(spec,limit=660,skip=0):
 for i in idlist(spec,"TO"):
  t=tofull(i)
  names=re.findall(r"\b(?:[A-Z][\w’'~:!\-]*|[a-z]+[A-Z][\w-]+)(?:(?:\s(?:and|&|at|of|no|de|the))? (?:[A-Z][\w’'~:!\-]*|109)){0,5}",t)
  ign='How The A An And With For From As To What Visit Spend Enjoy Check This Take During Enjoy While Another Located Use General Information Tips Travel Opening Walk How Convenience There Regardless One River Japan Time So Fall Here Many Monday More Before In It Park Japanese Visit This Day After You Where Just See If But Experience Tokyo Recommended Some Most They New Travel Line Families Station North South East West Other Besides Monday Many Hours For On If Most Your Some Tours Read At It Like Not Nearby Sunday About Edo Around Map Transportation Things Other Like Famous Since Beyond Before Year Around Even Access Only Now Have Check Opening'.split()
  z='|'.join(dict.fromkeys(q for q in names if len(q)>2 and q not in ign and not re.search(r'Get There|How To|Travel time| Airport:| Station$|\bLine$|[Gg]ardens in|[Mm]useums in|Find Out|Shopping in|From ',q)))
  print(i,len(t),z[skip:limit],('::'+str(len(z)) if len(z)>limit else ''))
  h=re.finditer(r'\b(?:closed|closing|relocated|renovation|no longer|suspended|restriction|require|booking|prohibit|advance|only available|reservations|under construction|permission|private property|reopen|sold out|forbidden|not permitted|dismantled)\w*\b',t,re.I)
  caution=' | '.join(t[max(0,w.start()-35):w.end()+36] for w in list(h)[:5])
  if caution: print('!',caution)
def check_to(spec):
 m=loadcsv("work/mentions.csv")
 for i in idlist(spec,'TO'):
  names={norm(s)for s in cc(i,TOC+"//a") if s and 4<=len(s)<=40}
  links=cc(i,TOC+"//a")
  links=links[:next((k for k,x in enumerate(links)if x in {"Outlying Area","Western Tokyo","Northern Tokyo","Islands","Central Tokyo","Southern Tokyo","Eastern Tokyo"}),len(links))]
  print(i,"|".join(x[:42]for x in links if len(x)>3 and not any(norm(x) in norm(r['sourceName'])for r in m if r['guide']=='G'+str(i).zfill(3)) and x in txt(i).split('Keywords')[0].split('Reference Link')[0]))
paths['ST']='//*[@class="articleBody articleSection"]'
def stread(seq,short=21):
 for i in idlist(seq,'ST'):
  v=stpairs(i)
  z=stmeta(i)
  print(i,z.get('changed',z.get('date','')),len(v),z['title'][:14],'|'.join(n[:short]for n,a in v))
  s=txt(i);f=[]
  for j,(n,a)in enumerate(v,1):
   if not a.startswith('東京都')or len(a)>49 or re.search('閉店|閉館|休業|移転|改装|閉業|終了|長期休|閉鎖',n):f.append(f'{j} {n[:18]} {a[:36]}')
  for q in re.finditer(r'閉店|閉館|休業|移転|改装|閉業|長期休|閉鎖|整理券|要予約|完全予約|販売終了|数量限定|入店制限|要来店|限定[一二三四五六七八九十0-9]+(?:食|膳|個)|要事前|PR|提供：|[【\\[]広告',s):
   if not re.search('臨時休業|閉店時間|閉店まで|閉店間際|閉店時刻',s[max(0,q.start()-3):q.end()+4]):f.append(s[max(0,q.start()-14):q.end()+16])
  if f:print('!','|'.join(f)[:365])
  writers=re.findall(r'(?:取材|文|構成|ライター)(?:[・、](?:[文撮影取材構成イラスト]+))?＝.{1,46}',s)
  if writers:print('＊','|'.join(writers)[:118])
def trbody(i):
 t=txt(i)
 t=re.split(r'Tokyo Vacation Checklist|Where Are These Places Located\?|Open the Tokyo map|For more Tokyo itineraries|More Tokyo Itineraries',t)[0]
 t=re.sub(r"Tokyo Holiday Essentials.+?(?:Guide|Visa|esim|an eSIM|Internet Access|Japan Bus|Japan Travel|Airalo|Tokyo travel insurance)\b",' ',t)
 t=re.sub(r"Check Hotel Availability.{0,158}",' ',t)
 return t
def trbrief(spec):
 for i in idlist(spec):
  s=trbody(i)
  names=re.findall(r"(?<![.!?] )\b[A-Z][\w\’‘\'\-]+(?:\s(?:of the|de|the|in|o|on|out|of|no|and|&|at|to|for))?(?:\s[A-Z][\w\’‘\'\-]+){0,5}",s)
  rem={"Japan","Itinerary","Tokyo","Japanese","Google Map","Tokyo Station","Booking","Tokyo Itineraries","Tokyo Travel","Klook","Kyoto","Google","Day","Florentyna Leow","Check Prices","Tokyo Districts","Chris Rowthorn","Tour","JR","Smith","Japan Rail Pass","Tokyo Hotel","Check","English","Yamanote Line","Tokyo Hotels","Metro","Tokyo Metro","Tokyo Holiday Essentials","Hotel Availability","Wikipedia","West","South","Ueno Station","Shinjuku Station","Friday","Monday","Trip","Sunday","Tokyo Map","North","Tokyo Guide","Line","Amazon","Tokyo Attractions","Sightseeing","East","Shibuya Station","Chris","Japan Travel","Where To Stay In Tokyo","Tokyo Station Hotel","Asakusa Station","Garden","Street","Booking.com","Japan Travel Insurance","Book Tokyo","Bullet Train","Tokyo Transport","Tokyo Itinerary","Wednesday","Tuesday","Saturday","Thursday","Kyushu","Book","Asia","Park","Take","Ginza Line","Internet","Tourists","Transportation","Places","Truly Tokyo","Japan Travel Guide"}
  print(i,len(s),', '.join(dict.fromkeys(n for n in names if len(n)>2 and n not in rem and not re.search(r'Station$|^Book |^Tokyo Train|^Bus |Travel Insurance|Credit Cards|^Where to Stay|^Japan Bus',n)))[:1270])
paths['JL']='//div[contains(@class,"article--content")]'
def japwords(i):
 arr=zone(i).xpath('.//p[not(ancestor::li)]')
 t=' '.join(string(x)for x in arr if len(string(x))>35)
 return '|'.join(dict.fromkeys(z for z in re.findall(r"\b[A-Z][\w'’!-]*(?:(?: no| of| of the| and| in| de| &)? (?:[A-Z][\w'’!-]*|[0-9]+)){0,4}",t)if len(z)>4 and not re.search(r"Japan|Address|Station|Click|^Tokyo$|^Before|^Ginza$|Along|Still|Yokohama|^After|Food|^Asakusa$|^Travel|^Chuo|^This|^Since|^According|^After|Walking|Line$|Shops|^These|Visitors|^Check|Store$|^Department|Popular|Official|^During|^Shibuya$|^About|Although|Information|^When|^Many|^Where|Currency|^Today|^Visit|^Explore|Restaurant|Recommended|^Tokyo Metro|^Tickets",z)))
paths['JW']='//div[@class="entry-content cf"]'
paths['WM']='//div[@class="c-post__detail"]'
def hanlast(spec):
 for i in idlist(spec,'HP'):
  s=txt(i).split("No. ")[0].split('Share Recommend')[0].split('No.12')[0]
  h=re.findall('information (.{1,96}?) 住所：',s)
  dates=hanmeta(i)
  print(i,len(h),len(hanadr(i)),dates.get('date',''),dates.get('by','')[:33],"|".join(h)[:230] if h else '|'.join(string(x)[:20]for x in zone(i).xpath('.//h2')[:6]))
  print(' •','|'.join(v.removeprefix('東京都')[:23]for v in hanadr(i))) 
  marks=[s[max(m.start()-17,0):m.end()+18]for m in re.finditer(r"(?i)閉店|閉館|休業|[＃#]PR|移転|完全予約|要予約|予約制|[0-9]食限定|整理券|予約必|入場制限|売り切れ次第",s)]
  if marks:print('!',"|".join(marks[:4]))
def sectionheads(i):
 t=zone(i)
 q=t.xpath(".//h2|.//h3")
 for j,h in enumerate(q):
  g=string(h)
  parts=[]
  for x in h.itersiblings():
   if x.tag in ['h2','h3']:break
   if x.tag in ('p','div','ul')and not re.search('tour|publish|image|button|toc|embed|author|sns|book|ad-|credit|relat',str(x.get('class')),re.I):parts.append(string(x))
  yield g,' '.join(parts)
def jwide(seq,width=140):
 for i in idlist(seq):
  print(i)
  for h,t in sectionheads(i):
   k=re.match(r'(\d+)\.\s*(.*?)$',h)
   if tag(i)=='JW'and not k and i not in ['598']: continue
   z=re.findall(r"\b[A-Z][\w'’!-]*(?:(?: no| of| of the| and| in| de| &| on)? (?:[A-Z][\w'’!-]*|[0-9]+)){0,5}",t)
   rubbish='The To Japan Japanese You Tokyo City This Located Image For If They There Website Official And With While Here Station Address Map There Their By On Opening It Don’t See A Asian An Food Photo Eating Walking Come Enjoy Tuesday Daily Closed From English Restaurant It’s When Eating Some According Visitors Whether CC License Information Free For Recommended Join Wonder About Included Venue Saturday Sunday How Perhaps Contact Lunch New Everyone Today You’ll One Cost Start Admission Service Price Best Other More Read Hours Monday Thursday Friday Wednesday Special Click Guide In March Hours Discover In If Day Shibuya Known Tokyo Station Tours Holiday'.split()
   v='|'.join(dict.fromkeys(w for w in z if w not in rubbish and w not in h and len(w)>2 and not re.search(r'Wikipedia|Creative Commons|[Ff]lickr|BY|Tours?|Photo|Wiki|Credit|^Tokyo Station|Blog|Facebook|Instagram|Official|Books?|JPY|Twitter|Start|Get|Guide|Japan Wonder|Commons|Google|Image',w)))
   print((k[1]+' '+k[2]if k else h)[:23],v[:width])
paths['ME']='//div[@class="post-body"]'
def tcseg(i,sel):
 d=list(sectionheads(i))
 for n in ids(sel):
  if int(n)<=len(d):print(i,n,d[int(n)-1][0][:20],d[int(n)-1][1])
def tcfoot(i):
 v=txt(i).split('Get our Tokyo Cheapo')[0]
 return '/'.join(m[0]for m in re.finditer(r'(?i)(?:(?:This )?[Pp]ost (?:was )?(?:first |originally )?published|[Ll]ast (?:changed|updated)).{0,95}',v))[:199]
def tcread(seq,w=31):
 for i in idlist(seq,'TC'):
  v=txt(i).split('Get our Tokyo Cheapo')[0]
  print(i,jeinfo(i).get('date','?'),len(v),tcfoot(i))
  heads=[]
  for h,s in sectionheads(i):
   if h.startswith('Get our'):break
   heads.append(re.sub(r'^[0-9]+[.]\s*','',h)[:w])
  print(' • ','|'.join(str(k)+v for k,v in enumerate(heads,1)))
  print(' • ','|'.join(str(k)+n[:23]+"@"+a[:27] for k,(n,a)in enumerate(tcinfo(i),1)))
  for kw in [r'(?i)\b(?:closed (?:in |until|for |due|since|down|as of|permanently)|relocat\w*|no longer|temporarily|shut down|moved (?:to|in)|now closed|open only|renovat\w*|has closed|shuttered|prohibit\w*|not open|book in advance|ban(?:ned)? |suspended|members only|reopen\w*|permanently|restricted|off limits|due to |[a-z]*lottery|[a-z]*reserve[ds]? in advance|reservations? (?:required|only|needed)|sponsore?d|partnership|cooperation|admission only|cash only|ticket lottery|discontinued|calendar|disappeared|[a-z]*torn down|ceased|under construction)\b']:
   f=' | '.join(v[max(0,m.start()-24):m.end()+38] for m in re.finditer(kw,v))
   if f: print(' !',f[:698])
def tcsum(seq,w=161):
 for i in idlist(seq,'TC'):
  print(i)
  for j,(h,v)in enumerate(sectionheads(i),1):
   if h.startswith('Get our'):break
   v=re.sub(r'Photo by [A-Za-zīō\-\.]{1,17}(?: [A-ZÒŌ][a-zōī]+[-A-Zōa-z]*)?','',v)
   z=re.findall(r"\b(?:[A-ZŌŪĀĪ][\w’'~:!\-]*|[a-z]+[A-Z][\w-]+)(?:(?:\s(?:and|&|at|of|no|de|the))? (?:[A-ZŌŪĀĪ][\w’'~:!\-]*|109)){0,5}|[\u3041-\u9fff]{2,}",v)
   z=list(dict.fromkeys(k for k in z if len(k)>2 and k not in h and not re.search('^Photo|Tokyo Cheapo|^Book|^Japan$|Hours|Address|Credit|Station|^This|^There|^You|^The$|^Tōkyō|^Pro|^Tokyo$|Website|^Read|^Access|^New [Yy]|^January|^December|^March|^May$|^August|^November|^February|^June|^October|^Sunday|^Monday|^Saturday|^Tuesday|^Thursday|^Wednesday|^Friday|^July|^September|^Hotel|Google|Twitter|^Japanese|^From$|^While|^What|^Official|^Klook|^Buy |^Shyam |^Aarohi |^Ziminski|^English|^Maria |^Photo |^None|^And$|^Also$|^Both$|^For$|^But$|^That|^One$|^Most|^With$|^Find$|^Your|^Take$|^Where$|^Some$|^More$|^Whether|^Day$|^Instead|^Then$|^Even$|^Try$|^Price$|^When$|^Step$|^After$|^Head$|^Here$|^Our$|^We$|^They|^Inside$|^However|^Lily |^Just$|^Want$|^Check$|^Look$|^More |^How$|^Why$|^Route$|^Don’t$|^See$|^It’s$|^Food$|^Stop$|^Getty|^Images|^Finally$|^Popular$|^Make$|^Feel$|^Walk$|^Each$|^Other$|^Around$|^JR$',k)))
   if z:print(j,h[:11],('|'.join(z))[:w])
def stscan(seq,limit=20):
 for i in idlist(seq,'ST'):
  v=stpairs(i)
  z=stmeta(i)
  print(i,z.get('changed',z.get('date','')),len(v),z['title'][:15],'|'.join(str(j)+n[:limit]for j,(n,a)in enumerate(v,1)))
  s=txt(i);f=[]
  for j,(n,a)in enumerate(v,1):
   if not n or not a.startswith('東京都')or len(a)>42 or re.search('閉店|閉館|休業|移転|改装|閉業|終了|長期休|閉鎖',n):f.append(f'{j} {n[:17]} {a[:25]}')
  hs=cc(i,STBODY+'//h2')
  if not v:print(' ✷',len(s),'|'.join(k[:21]for k in hs[:7]));continue
  for q in re.finditer(r'閉店|閉館|休業|移転|閉業|長期休|閉鎖|整理券|要予約|完全予約|予約制|予約が必要|予約必須|事前予約|貸し切り|立入禁止|立ち入り禁止|立ち入り不可|[立入]れない|休止|非公開|工事中|販売終了|数量限定|入店制限|要来店|限定[一二三四五六七八九十0-9]+(?:食|膳|個)|要事前|【PR】|提供：|協力：|[【\\[]広告|要連絡|[土日]のみ営業|土のみ|日曜のみ|見学不可|拝観不可|見学は|予約のみ',s):
   section=s[max(0,q.start()-8):q.end()+8]
   if not re.search('臨時休業|閉店時間|閉店まで|閉店間際|閉店時刻|売り切れ次第閉店|閉館.*分前|分前に閉館|閉館時間|ヶ月に1回程度|休館日|写真提供：',section):f.append(s[max(0,q.start()-12):q.end()+14])
  if f:print('!',"|".join(dict.fromkeys(f))[:526])
  writers=re.findall(r'(?:取材|[文⽂]|構成|ライター)(?:[・、](?:[文⽂撮影取材構成イラスト]+))?＝(.{1,94}?)(?= 撮影＝| 『| 取材| さんたつ| クーポン| 文|$)',s)
  if writers:print('＊','|'.join(dict.fromkeys(writers))[:103])
paths['TAK']='//*[@id="primary"]'
