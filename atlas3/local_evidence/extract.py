from visitor import *
def pairs(x,fd):
 if type(x)==list:
  for q in x:pairs(q,fd)
 if type(x)!=dict:return
 if 'aggregateRating' in x and isinstance(x['aggregateRating'],dict):
  r=x['aggregateRating']
  pa={k:x[k] for k in ['@type','name','address','geo','sku'] if k in x}
  pa['rating']={k:r[k] for k in ['ratingCount','ratingValue','reviewCount','bestRating','worstRating'] if k in r}
  if pa not in fd:fd.append(pa)
 for k,v in x.items():
  if k.lower() not in ['review','reviews','reviewer','author','user','users','reviewbody','comments']:pairs(v,fd)
def facts(t,d,pub):
 data=[]
 for txt in t.xpath('//script[@type="application/ld+json"]/text()'):
  try:pairs(json.loads(txt),data)
  except ValueError:pass
 if data:d['structured']=data
 print('structured',str(data)[:740])
 # Extract visible, public visitor facts only. Ignore customer reviews and profile names.
 keys=r'(?i)^(?:體驗地點|地點名稱|地點資訊|行程介紹|兌換地點|集合地點|如何抵達|景點地址|地址|開放時間|使用時間|有效期限|營業時間|適用對象|使用對象|票券使用|注意事項|費用包含|憑證使用|銷售對象|使用須知|限制對象|購買須知|預訂須知|適用地區|適用人群|年齡限制|參加資格|需知|入場時間|入場方式|票券說明|門票說明|預訂確認|(?:廣東省)?深圳市|中國廣東省深圳市|中國深圳市|地點：|地址：|Location:|Address:|Valid for|Eligibility|Opening hours|需提前|此票|僅限|限港|港澳居民|非中國|華強北|[0-5][.][0-9]{1,2}(?:\s*/\s*5|\s*\(?\d+\s*則評價)|\d{1,5}\s*(?:條|則|個)?評[論價])'
 markers=r'(?i)(?:寶安區|福田區|京基|世紀匯|地心公園|DX.PARK|營業時間|需提前|限港澳|港澳居民|不適用於|中國大陸|華強北|深南中路|[0-5][.][0-9]{1,2}\s*/\s*5|有效身分|入場限制|中國內地|此產品僅|適用於|本產品限|實名制|現場兌換|現場換票|場地地址|場館地址|現場請|換領方式|使用方法|門票包含|兒童|成人票|指定時間|必須|須提前|必需|身份證|護照|出生日期|港澳|限用|持有|憑證|攀岩|擊劍|擲斧|射擊|步槍|射箭|保齡|籃球|足球|冰壺|卡丁|溜冰|滑雪|旱冰|滑板|跳床|彈床|蹦床|槍戰|遊戲|飛鏢|棒球|網球|皮艇|騎行|競技|VR|滑梯|碰碰|變裝|漢服|換裝|崑曲|用餐|妝造|舞蹈|健身|難度|身高|禁帶|穿著|開放|入場|參與|禁穿)'
 lines=[]
 for el in t.xpath('//body//*[self::li or self::p or self::strong or self::dt or self::dd or self::span or self::h1 or self::h2 or self::h3 or self::h4 or self::div]'):
  if el.xpath('ancestor::*[contains(@class,"comment") or contains(@class,"review-item") or contains(@class,"user-review") or contains(@class,"review-body") or contains(@class,"review-content")]'):continue
  tx=norm(el.text_content());ty=el.tag
  if len(tx)>155 or len(tx)<2 or tx in lines:continue
  if re.search(keys,tx) or re.search(markers,tx) or ty in ['h1','h2','h3'] and len(tx)<55:lines.append(tx)
 d['facts']=lines[:100]
 print('selected facts',str(d['facts'])[:750])
 d['summary']=norm(' '.join(t.xpath('//meta[@name="description"]/@content')))[:345]
 print('summary',d['summary'])
def kk(t,d,pub):
 scripts=t.xpath('//script[@id="__NUXT_DATA__"]/text()')
 if not scripts:return
 z=json.loads(scripts[0])
 def val(n):
  if type(n)==int and 0<=n<len(z):
   if type(z[n]) in [str,int,float,bool]:return z[n]
 fields=r'(?i)^(prod_oid|prod_mid|product_id|productName|product_name|name|sale_status|rating_count|rating_star|rating_total|avg_score|rating_value|score|best_rating|rating_max|max_rating|ratingNum|total_rating|total_rating_count|review_count|latitude|longitude|lat|lng|lon|address|place_name|location_name|zipcode|area_name|province_name|country_name|city_name|product_status|poi_name|readable_url)$'
 pairs=[]
 for x in z:
  if type(x)!=dict:continue
  if not any(re.fullmatch(fields,k) and k not in ['name','score','country_name'] for k in x):continue
  q={k:val(v) for k,v in x.items() if re.fullmatch(fields,k) and val(v)!=None and len(str(val(v)))<170}
  if (not set(q).intersection(['prod_oid','prod_mid','product_id','rating_star','address','latitude','lat','place_name','rating_count'])) or len(q)<2:continue
  if q not in pairs:pairs.append(q)
 d['product_facts']=pairs;print('products',str(pairs)[:1400])
def process(t,d,pub,mode):
 if mode=='directory':
  d['links'].update(absolute_labeled_links(t,d['url'],r'(/(category|shop|destinations|city)/|/dianping|/shenzhen|/shoplist|/poi/|/sight/|/travel/|/trip/|/guide/|釣蝦|手作|陶藝|攻略|/food/|/shopping/|/restaurant/)'))
 if mode in ['kk','klook','venue','booking']:facts(t,d,pub)
 if mode=='kk':kk(t,d,pub)
 if mode in ["kl","klook","venue"]:kl(t,d,pub)
 if mode in ["venue","klook"]:venue_facts(t,d,pub)
 if mode in ["venue","klook"]:venue_location(t,d)
 if mode in ["catalog","local"]:catalog(t,d,pub,mode)
 if mode=='local':local_address(t,d,pub)
 if mode=="gyg":gyg(t,d,pub)

def kl(t,d,pub):
 # Keep page-level metadata and score/count text in displayed listing cards.
 cardlist={}
 for a in t.xpath('//a[@href]'):
  u=urlsplit(urljoin(d['url'],a.get('href')))
  if u.hostname!='www.klook.com' or not re.search('/activity/|/destination/|/food/|/fnb/|/shop/|/attractions/|/poi/',u.path):continue
  url='https://'+u.hostname+u.path
  name=norm(a.text_content())
  if not name:name=norm(' '.join(a.xpath('.//img/@alt')))
  if len(name)>180 or not name:continue
  if len(cardlist.get(url,''))<len(name):cardlist[url]=name
 d['cards']=cardlist
 evidence={}
 for x in t.xpath('//body//*[contains(@class,"review-count") or contains(@class,"poi-card-score")]'):
  for a in [x]+list(x.iterancestors())[:7]:
   refs=a.xpath('.//a[contains(@href,"/activity/") or contains(@href,"/poi/") or contains(@href,"/destination/p")]/@href')+[a.get('href','')]
   refs=sorted(set(urljoin(d['url'],u).split('?')[0] for u in refs if re.search('(?:/activity/|/poi/|/destination/p)',u)))
   if len(refs)!=1:continue
   raw=norm(a.text_content())
   if len(raw)>210:continue
   k=refs[0]
   if k in cardlist and ('/ 5' in raw or '/5' in raw or '評價' in raw):
    evidence[k]=raw;break
 d['single_card_notes']=evidence
 print('matched visitor cards',len(evidence),str(list(evidence.items())[:2])[:450])
 temp=collections.Counter()
 for el in t.xpath('//body//*[contains(@class,"rating") or contains(@class,"score") or contains(@class,"review-num") or contains(@class,"review-count")]'):
  cls=el.get('class');tx=norm(el.text_content())
  if len(tx)>55 or not tx:continue
  if re.search(r'^[(（]?[0-9,\.kK]+',tx):temp[cls,tx]+=1
 d['displayed_scores']=[{'label':k[0],'text':k[1]}for k,v in temp.most_common(65)]
 print('score examples',str(d['displayed_scores'][:6])[:430])
 if '/activity/' in d['url']:
  d['page_marks']=list(dict.fromkeys(re.findall(r'(?i)(?:[0-5][.][0-9]{1,2}\s*/\s*5(?:\s*[(（]?[0-9kK,+.]+\s*(?:則|個)?評[論價])?|[0-9,.kK]+\s*(?:則|個)?評[論價]|(?:[0-5][.][0-9]{1,2}\s*))',pub[:670])))[:8]
  print('page marks',d['page_marks'])
  d['coordinates']=list(dict.fromkeys(re.findall(r'(?i)((?:lat(?:itude)?|lon(?:gitude)?|lng)[\\"]*\s*[:=]\s*[\\"]?(?:22[.]\d{3,}|11[34][.]\d{3,}))',' '.join(t.xpath('//script[not(@src)]/text()')))))[:12]
  print('coords',d['coordinates'])

def venue_facts(t,d,pub):
 keys=r'(?i)(?:DX.PARK|HOP.DX|前海HOP|寶華站|寶安區|兴华一路|興華一路|Klook.{0,18}評價|聯合評分|周邊|附近玩樂|住[宿店]評價|遊客評價|網友評價|人氣活動|活動評價|[0-5][.][0-9]+\s*/\s*5|[0-9]+\s*則評價|平台評價|預訂評價|訪客評價|香港居民|港澳|身高要求|身分證|身份證|國籍限制|適用對象|不適用於|閉店|每位|入場方式|Harbour|Station Exit|Exit B2|Qianhai|Baoan|Bao.hua|Activities|Indoor|[Gg]ame|[Ss]ports|[Ss]hoot|[Cc]limb|[Gg]olf|[Dd]rift|[Bb]ump|[Aa]rrow|[Rr]acing|[Bb]owl|[Dd]arts|[Vv][Rr] |[Pp]ool|[Ss]kate|[Hh]ockey|[Ff]ishing|[Ss]imulator|[Bb]aseball|[Tt]ennis|[Cc]inema|[Ff]ootball|[Rr]oom|[Tt]rampoline|[Cc]urling|[Ss]kiing|[Rr]esidents|[Mm]ainland|[Mm]acao|[Ii]dentity|[Mm]acau|[Hh]ong [Kk]ong|[Rr]eservation|[Pp]assport|[Rr]edemption|[Gg]uests|[Pp]ayment|[Tt]icket|[Aa]ccess|[Ww]ristband|[Ee]ntrance|[Tt]ime [Ll]imit|[Ll]ocker|[Bb]ath|[Pp]ool|[Cc]hildren|[Aa]dult|[Ss]auna|[Ss]team|[Ss]pa|[Ff]ruit|[Tt]herapy|[Ff]utian|[Ss]hower|[Bb]ooking|[Ii]nclud|[Ss]kate|[Dd]riving|[Tt]rack|[Vv]alid|[Pp]ackage|[Rr]oad|[Ss]treet|[Ww]ater|[Hh]ot [Ss]pring|[Cc]omplimentary|[Cc]onsumption|熱湯|泡湯|浴池|浴場|湯泉|桑拿|港澳|汗蒸|成人|男士|女士|水果|最低消費|過夜|身分|证件|證件|沐浴|小時|免費|複式|凭证|憑證|請於|提供|有效期|按摩|福田區|深圳市|口岸|出示|本店|溫泉|遊戲區|歡樂|模擬|卡丁|多層|廣場|單店|不限次|到店|樓層|淋浴|身分證|憑證|自助餐|票券|收費|浴衣|消費|果汁|貴賓|免費|護照|有效證件|入場|營業|小時|場地|憑票|洗浴|開放|旅客|僅限|[Rr]ate|[Ff]ee|[Pp]rice|[Ff]loor|[Vv]oucher|[Ll]ocation|[Aa]ddress|[Hh]ours?|[Ll]uggage|[Ss]torage|[Ss]tation|[Tt]rain|[Rr]ailway|[Kk]araoke|[Ss]team|[Tt]reatments?|[Ff]ood|[Dd]ining|[Rr]elax|[Oo]pen|[Vv]alid|[Ii]dentity|[Pp]urchase|[Aa]dmission|[Hh]otel|[Bb]uffet|[Hh]ydrotherapy|[Dd]rink|[Gg]uest|[Ww]ristband|[Tt]owel|[Dd]eposit|[Dd]aily|[Ff]ree|[Dd]ates?|[Rr]eception|[Ss]ervice|[Ff]acilities|[Ss]nacks|[Rr]ules|[Ss]pa|[Ll]ounge|[Rr]eserve|[Rr]estrict|[Dd]ate|[Bb]ook|[Ss]urcharge|[Ss]hould|[Mm]ust|[Uu]se|[Rr]equire|[Ii]dentification)'
 facts=[]
 for el in t.xpath('//body//*[self::li or self::p or self::span or self::div or self::h2 or self::h3 or self::h4 or self::h5 or self::figcaption or self::strong or self::img]'):
  if el.xpath('ancestor-or-self::*[contains(@class,"review-card") or contains(@class,"review-item") or contains(@class,"user-review") or contains(@class,"review-body") or contains(@class,"review-content") or contains(@class,"comment-item")]'):continue
  tx=norm(el.get('alt','') or el.text_content())
  if len(tx)>138 or len(tx)<2 or tx in facts:continue
  if re.search(keys,tx) or el.tag in ['h2','h3','h4'] and len(tx)<48:facts.append(tx)
 d['place_notes']=facts[:140]
 print('place details',str(facts[10:30])[:540])

def venue_location(t,d):
 # Restrict output from the static page to strings explicitly labeled as a place address.
 labels=r'(?:meetingPointAddress|venueAddress|streetAddress|address_name|placeAddress|place_address|locationName|location_name|meeting_address|activity_address|experienceAddress|formatted_address|address_line_1|address|poiName|poi_name|addressTitle|locationAddress)'
 addresslist=[]
 for txt in t.xpath('//script[not(@src)]/text()'):
  for a in re.finditer(r'(?i)(?<![a-z])'+labels+r'["\']?\s*:\s*["\']([^"\'<>\\\n]{4,130})["\']',txt):
   raw=a[1].strip()
   if re.search(r'(?i)shenzhen|futian|深圳|湯崎|汤崎|福田|皇岗|港城|港華|裕亨|渔农|漁農|口岸|tenz|hop|商場|商场|商業|商业|路|街道|中心|樓|[0-9]号|[0-9]號|商业|\broad\b|floor|shuiwei|station|plaza',raw):addresslist.append(raw)
 d['listed_addresses']=sorted(set(addresslist))
 print('visitor address labels',str(d['listed_addresses'])[:450])

def catalog(t,d,pub,mode):
 pairslist=[]
 for st in t.xpath('//script[@type="application/ld+json"]/text()'):
  try:pairs(json.loads(st),pairslist)
  except ValueError:pass
 d['structured']=pairslist
 key= r'(?i)(?:Shenzhen|Guangdong|Dongmen|Nantou|Dafen|Futian|Nanshan|Shekou|Huaqiang|Luohu|深圳|廣東|福田|羅湖|羅湖|華強北|東門|南山|南頭|大芬|蛇口|湯崎|水療|湯泉|美食街|城中村|市集|大眾點評|[^A-Za-z]tenz[^A-Za-z])'
 details={}
 for a in t.xpath('//body//a[@href]'):
  u=urlsplit(urljoin(d['url'],a.get('href')))
  if u.hostname!=urlsplit(d['url']).hostname or u.scheme!='https' or u.username or u.password or re.search('shopcart|cart/|login|/api/|booking|checkout|track-|/s/|auth|token|wishlist|signup|account|/user/|verify|search|javascript|captcha',u.path,re.I):continue
  l=norm(a.text_content())
  if not re.search(key,unquote(u.path)+' '+l):continue
  if not l:l=norm(' '.join(a.xpath('.//img/@alt')))
  link='https://'+u.hostname+u.path
  if len(l)>270 or href_user(a):continue
  if link not in details or len(details[link])<len(l):details[link]=l
 d['target_refs']=details
 notes=[]
 for x in t.xpath('//body//*[self::h1 or self::h2 or self::h3 or self::h4 or self::span or self::div or self::p or self::li]'):
  if href_user(x):continue
  tx=norm(x.text_content())
  if len(tx)<3 or len(tx)>160 or tx in notes:continue
  if re.search(r'(?i)(?:湯崎|汤崎|TENZ|港城華庭|港城华庭|漁農村|渔农村|裕亨路|裕亨道|大眾點評|[1-5][.]\d+\s*/\s*5|[1-5][.]\d+\s*星|[1-5][.]\d+\s*分|[1-9][0-9,]*\s*(?:則|位|名|個|條|人次)(?:評論|評價|網民|人評分)|[0-9,.]+\s*reviews?\b|[0-9,.]+\s*ratings?\b)',tx):notes.append(tx)
 d['target_fields']=notes[:90]
 print('directory details',len(details),'rating fields',len(notes),'target samples',str(list(details.items())[:4])[:540],str(notes[:3])[:330])
 print('structured summary',len(pairslist),str(pairslist[:2])[:370])
def href_user(x):
 return x.xpath('ancestor-or-self::*[contains(@class,"user-content") or contains(@class,"comments") or contains(@class,"user-review") or contains(@class,"review-card") or contains(@class,"review-text") or contains(@class,"review-body") or contains(@class,"comment-item") or contains(@class,"personal-info")]')

def gyg(t,d,pub):
 # Keep only published operator, meeting, scope and terms. Never retain individual reviewer prose.
 catalog(t,d,pub,'catalog')
 full=[]
 for st in t.xpath('//script[@type="application/ld+json"]/text()'):
  try:z=json.loads(st)
  except ValueError:continue
  def parse(q):
   if isinstance(q,list):
    for a in q:parse(a)
   if isinstance(q,dict):
    if 'aggregateRating'in q:
     row={k:q[k]for k in ['name','url','location','organizer','organiser','provider','seller','brand','address','identifier','sku','aggregateRating']if k in q}
     for k in ('provider','seller','organizer','organiser','brand'):
      if isinstance(row.get(k),dict):row[k]={e:b for e,b in row[k].items() if e in ['name','@type','url']}
     if isinstance(row.get('location'),dict):row['location']={e:b for e,b in row['location'].items() if e in ['name','address','geo','@type']}
     if row not in full:full.append(row)
    if '@graph'in q:parse(q['@graph'])
  parse(z)
 d['events']=full
 print('structured logistics',str(full[:2])[:1100])
 extracts=[]
 rgx=r'(?i)(?:activity provider|meet(?:ing)?\s*(?:point|location|your|at|outside|the|location)|start(?:ing)?(?:\s+from|\s+at|\s+point|\s+location)|public transport|exit\b|metro\b|\bstation\b|\bentrance\b|\bbuilding\b|mall\b|\bport\b|\bhotel\b|\bpick.?up\b|lobby|provider\s*:|\baddress\b|\bpark\b|drone|robot(axi|ics|s| taxi)|driverless|self.driv|\bev\b|showroom|autonomous|factory|transportation|passport|availability|technology|itinerary|included|optional|what to bring|look for|Kempinski|\bGen.?Z\b|\bHouhai\b|science museum|\broad\b|\bexit\b|station\b|\bvisa\b|exact location)'
 for el in t.xpath('//body//*[self::a or self::h1 or self::h2 or self::h3 or self::h4 or self::li or self::span or self::p or self::div or self::dd or self::dt]'):
  if el.xpath('ancestor-or-self::*[contains(@class,"review") or contains(@data-test-id,"review") or contains(@class,"recommendation") or contains(@class,"activity-card") or contains(@class,"single-review") or contains(@class,"featured-review") or contains(@class,"carousel-item") or contains(@data-testid,"review")]'):continue
  tx=norm(' '.join(el.itertext()))
  if len(tx)>390 or len(tx)<4 or tx in extracts:continue
  if (el.tag=='a' and re.search('-s[0-9]',el.get('href',''))) or re.search(rgx,tx):extracts.append(tx)
 d['activity_fields']=extracts[:160]
 relevant=[]
 for line in t.xpath('//body//text()[not(ancestor::script or ancestor::style or ancestor::noscript)]'):
  tx=norm(line)
  if not tx or len(tx)>13000:continue
  if any('review' in (el.get('class')or'') or 'review' in (el.get('data-test-id')or'') for el in line.getparent().iterancestors()):continue
  for sent in re.split(r'(?<=[.!?])\s+',tx):
   if re.search(r'(?i)meeting (?:location|point)|pick.?up|\bmetro\b|meet (?:your|us|at|outside)|\bexit\b|\bnear\b|station|\broad\b|shenzhen bay|park entrance|lobby|main entrance|kempinski|drop.?off|where to meet|start (?:at|from)|location may|\barrival\b|exact location|\bsubway\b|entrance of',sent) and 6<len(sent)<330 and sent not in relevant:relevant.append(sent)
 d['meeting_terms']=relevant[:30]
 print('logistical facts',str([t for t in extracts if re.search('(?i)station|exit|meet(?:ing)?|start(?:ing)? location|provider|Kempinski|lobby',t)][:8])[:960])

def local_address(t,d,pub):
 names=r'(?i)湯崎|汤崎|TENZ|東港城|东港城|港城華庭|港城华庭|漁農村|裕亨路|裕亨道|福田口岸|阿奇拉|中洲灣|地心公園|中洲湾'
 rows=[]
 for m in re.finditer(names,pub):
  label=m[0]
  snippet=pub[max(m.start()-35,0):m.end()+310]
  if re.search(r'地址|[一二三四五0-9]號|裕亨|港城|火車站|[路街道]口|大廈|商場|地點',snippet) and not any(s['hit']==label and s['nearby']==snippet for s in rows):
   rows.append({'hit':label,'nearby':snippet})
 d['place_references']=rows[:16]
 print('address references',str([k for k in rows if re.search('TENZ|湯崎|東港城',k['hit'],re.I)][:2])[:720])
