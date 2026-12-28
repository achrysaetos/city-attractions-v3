"""Extract only public place, scheduling and review facts for selected traveler-facing product pages."""
import csv,json,re,sys,collections
from pathlib import Path
from urllib.parse import urljoin,urlsplit
from visitor import norm
TAGS=r'(?i)craft|program|soba|ramen|yatsuhashi|wagashi|tea|cultural|traditional|ukiyo|kimono|maiko|knife|tea[- ]?ceremony|ceramic|jewel|sushi|sake|karate|geisha|matcha|kintsugi|takoyaki|street-food|pottery|ring|wood|glass|silver|copper|metal|paper|perfume|stage|dyeing|ninja|samurai|sword|performance|sweets|calligraphy|lantern|metal|chopstick|batik|perfume|bead|peranakan|satay|curry|laksa|dragon boat|biking|cycling|bicycle|bake|classes|night-trips|food-drinks|baking|dining|sailing|tea-house|culture|harbou?r|遊船|帆船|食品|壽司|染|料理|蕎麥|拉麵|拉面|陶|陶藝|和菓|宇治|製作|銀|職人|茶|藝妓|忍者|武士|和服|茶道|刀|匠|舞妓|歌舞伎|活動|樂器|繪畫|傳統|粵|舞獅|港式|工坊|香水|燒|風呂|親手|雞尾酒|現做|拉茶|廚|主題體驗|糕點|歌劇|相撲|船|美食|米其林|workshops?|cooking|craft|heritage|class|opera|theat(?:er|re)|performances?|musical|shows?|danc[ei]|acrobat|circus|calligraphy|tea-[ce]|tea-t|banquet|arts|food-drinks|immersive|musicals|acroba|make-up|theatre|batik|pottery|painting|dumpling|bun-making|handmade|handcraft|handicraft|hand[- ]?pulled|kitchen|woodwork|paper|mahjong|ceremony|traditional|tea[- ]house|culture|cruise|sailing|boat|river|huangpu|comedy|lǎo|laoshe|peking|Kung.?fu|huguang|red-theat|red-stage|beitou|peitou|hot[ -]?springs?|onsen|kagaya|gaia|bath|taipei[- ]?eye|pineapple|home[- ]?cook|xia[o]?[ -]?long|xiao-long|liyu[a]n|chaoy[a]ng|tai[- ]?chi|spa|taiwanese cooking|resort|tea[- ]?culture|food[- ]?(?:tours?|classes)|夜遊|夜游|黃浦|黄浦|京劇|京剧|雜技|杂技|演出|戲劇|杂技|马戏|馬戲|牛肉麵|手作|文化體驗|文化体验|演藝|演艺|餃子|小籠包|馄饨|課程|课程|料理|烹飪|体验课|胡同|茶館|茶馆|書法|手工|工作坊|北投|湯屋|溫泉|温泉|鳳梨酥|文創|江南|遊輪|遊船|表演|演出|相聲|相声|功夫|外灘|外滩|烘焙|手做|剪紙|礼服|陶藝|水墨|瓷器|中華文化|國粹|非遺|非遗|傳統|传统|景泰藍'
CITIES={'ky':r'Kyoto|京都','os':r'Osaka|大阪','ty':r'Tokyo|東京','hk':r'Hong Kong|hong-kong|香港|港島|九龍|新界','sg':r'Singapore|新加坡|星加坡','sh':r'Shanghai|上海','bj':r'Beijing|北京','tw':r'Taipei|北投|台北|臺北|Beitou'}
BADLINK=r'(?i)(?:/member|/login|/signup|/account|/auth|token=|ajax|/api/|/s/|/[a-z-]*search|/register/|visitor-id|checkout|/booking/|/reviews/|/voucher/|/profile/|/my_klook/|/settings/|/user/|/nuxt_page/|/preview/|/privacy|/gift/|/order/|/cart/|/transfer/)'
BADTEXT=r'(?i)(?:user-review|reviews?-item|reviews?-text|comment-item|review-content|review-author|guest-review|customer-review|review-card|review-container|review-body|most-helpful|review-detail|user-content|star-review|testimonial|verification|tourist-info|related-product|destination-footer|terms-of-use|global-footer|reviews__|author|profile|traveller-review)'
def labels(t,d,c):
 host=urlsplit(d['url']).hostname; known={}
 for a in t.xpath('//a[@href]'):
  z=urlsplit(urljoin(d['url'],a.get('href')))
  if z.scheme!='https' or z.hostname!=host or z.username or z.password or re.search(BADLINK,z.path) or not z.path.startswith('/'):continue
  u='https://'+host+z.path
  if host=='www.klook.com' and not re.search('/(?:activity|destination)/',z.path):continue
  if host=='www.getyourguide.com' and not re.search('(?:-l[0-9]+/|-t[0-9]+/)',z.path):continue
  if host=='www.kkday.com' and not re.search('/(?:product|category|destination)/',z.path):continue
  if host in ('www.klook.com','www.kkday.com'):
   lang=urlsplit(d['url']).path.split('/')[1]
   if lang in ['zh-HK','zh-TW','zh-hk','zh-tw','en-SG','en-HK','en-sg','en-hk'] and not z.path.startswith('/'+lang+'/'):continue
  l=norm(' '.join(a.itertext())) or norm(' '.join(a.xpath('.//img/@alt')))
  if not re.search(CITIES[c]+'|'+r'/c[0-9]+-(?:kyoto|osaka|tokyo|singapore|hong-kong)/',l+' '+u,re.I) and not re.search(TAGS,l+' '+u):continue
  if len(l)>260 or '@' in l:continue
  valuable=re.search(TAGS,l+' '+u) or re.search('(?:-l[0-9]+/$|/(?:c[0-9]+-shanghai|c[0-9]+-beijing|c[0-9]+-taipei)/$|/1-things-to-do/|/(?:tw-taipei|cn-shanghai|cn-beijing)$)',u,re.I)
  if re.search(CITIES[c]+'|'+r'/c[0-9]+-(?:kyoto|osaka|tokyo|singapore|hong-kong)/',l+' '+u,re.I):valuable=True
  if not valuable and not re.search('/activity/|/product/|-t[0-9]+/',u):continue
  if u not in known or len(known[u])<len(l):known[u]=l
 d['related']=known
 if host=='www.klook.com':
  cards={}
  for x in t.xpath('//body//*[contains(@class,"review-count")]'):
   for par in [x]+list(x.iterancestors())[:6]:
    u={urljoin(d['url'],u).split('?')[0].split('#')[0] for u in par.xpath('.//a[contains(@href,"/activity/")]/@href')+[par.get('href','')] if '/activity/' in u}
    if len(u)!=1:continue
    u=next(iter(u))
    if u not in known:continue
    tx=norm(' '.join(par.itertext()))
    if len(tx)<=245 and re.search(r'[0-5][.]?[0-9]{0,2}\s*/\s*5',tx):
     cards[u]=tx;break
  d['card_labels']=cards
 if host=='www.kkday.com':
  lst=[]
  for txt in t.xpath('//script[@id="__NUXT_DATA__"]/text()'):
   try: data=json.loads(txt)
   except ValueError:continue
   def value(ix):
    if type(ix)==int and 0<=ix<len(data):
     y=data[ix]
     if type(y) in [str,int,float,bool] and len(str(y))<230:return y
   for row in data:
    if not isinstance(row,dict):continue
    if ('rating_count' in row and 'rating_star' in row and 'prod_oid'in row) or ('latitude'in row and 'longitude'in row):
     z={k:value(row.get(k))for k in ['name','prod_oid','rating_count','rating_star','sale_status','latitude','longitude','address','location_name','place_name']if k in row and value(row[k])!=None}
     if z and z not in lst:lst.append(z)
  d['card_data']=lst
def schema(t,d,detail):
 out=[]
 def walk(s):
  if isinstance(s,list):
   for x in s:walk(x)
  elif isinstance(s,dict):
   if 'aggregateRating'in s and isinstance(s['aggregateRating'],dict):
    q={k:v for k,v in s.items() if k in ['@type','url','name','address','geo','sku','identifier'] and len(str(v))<460}
    q['rating']={k:v for k,v in s['aggregateRating'].items()if k in ['ratingValue','bestRating','worstRating','ratingCount','reviewCount']}
    if detail:
     if isinstance(s.get('description'),str):q['description']=norm(s['description'])[:285]
     for k in ['location','brand','organizer','provider']:
      if isinstance(s.get(k),dict):
       q[k]={t:a for t,a in s[k].items() if t in ['name','address','geo','url'] and len(str(a))<370}
     offer=s.get('offers')
     if type(offer)==dict:q['offer']={k:v for k,v in offer.items() if k in ['priceCurrency','lowPrice','price','availability','validThrough'] and len(str(v))<80}
    if q not in out:out.append(q)
   for k,v in s.items():
    if k not in ['review','reviews','reviewer','creator','author','user','customer','member','comments','itemReviewed','aggregateRating'] and type(v)in [list,dict]:walk(v)
 for txt in t.xpath('//script[@type="application/ld+json"]/text()'):
  try:walk(json.loads(txt))
  except ValueError:continue
 d['schema']=out
def pubfacts(t,d):
 choose=r'(?i)(?:meeting|location|address|entrance|arrive|departure|passport|local ID|ID card|valid ID|ID document|proof of|visitor|resident|tourist|reservation|booked|ticket|seat|assigned|duration|minutes|hour|time limit|present|voucher|redeem|ticketing|restricted|age|closed|cancelled|unavailable|included|extra cost|optional|start at|starting|metro|MRT|subway|station|exit|gate|nearby|hotel|theater|theatre|intersection|house|pier|wharf|dock|cruise|river|boat|overlook|bank|building|street|district|floor|road|number|[0-9]F|5[0-9][0-9]|side of|please go|qi[a]nmen|hutong|square|near|No[.]|number [0-9]|short walk|your guide|broadway|lobby|front desk|check[ -]?in|courtyard|pick up|gate|journey|visibility|hall|branch|landmark|validity|pets|children|under [0-9]|per person|group|admission|schedule|opening|collection|early|extra charge|surcharge|fee|access|fee|require|advance|days? in advance|bring|pool|nude|shower|bathing|suite|bath|hot spring|swimwear|swimsuit|swim cap|shower cap|clothes|男女|guide|operator|provider|Taiwanese|dough|wok|dumpling|pork|dishes|class|knead|bun|recipe|kitchen|local market|soup|hand[ -]?made|cook|eat|meal|apron|chef|language|stage|music|scene|stunt|drama|behind|backstage|puppet|performer|acrobatic|aerial|motor|globe|troupe|song|warrior|martial|warrior|opera|tent|show|makeup|make-up|subtitle|English|surtitles|cultural|repertoire|actress|actor|theatrical|viewpoint|harbour|port|outdoor|indoor|voucher|class|Bus|Taipei Eye|Beitou|Hot spring|Taipei|Beijing|Shanghai|[0-9]:[0-9])'
 cjk=r'(?:地址|號|街道|路[一二三四五六七八九十0-9]|參加|預約|預訂|預定|接待|身高|禁止|不可|不得|需要|須[於要提前攜]|需提前|不適用|費用|限制|政策|兌換|退票|現場|憑證|提供|集合|場次|時間|營業|公休|休館|最遲|最晚|提前|護照|身分|證件|國籍|有效|特定|限定|地點|園區|室內|室外|男女|泳|裸湯|湯池|入場|入館|雙人|使用|小時|分鐘|樓層|捷運|主舞台|劇場|展演|演出|座位|上船|下船|碼頭|航線|往返|自由行|不含|不包含|需另|地鐵|出口|原價|大陸|港澳|台灣旅客|臺灣旅客|請出示|限時|菜單|餐點|點心|麵條|麵包|糕點|製作|手工|餡料|體驗|DIY|岸邊|沿途|大眾|大堂|溫泉|水質|白磺|青磺|冷泉|節目|安全|語言|訂位|取票|門票|所在地|免費|單次|每人|換票|滑雪)'
 score=r'(?i)^(?:\d[.]?\d{0,2}\s*/\s*5|[\d,.]+\s*(?:reviews?|ratings?|則評價|個評價|旅客評價|則評論)|[\d][.]\d{1,2}\s+(?:[\d,.]+\s+reviews?|\d+\s*則評價))'
 snippets=[]; ratings=[]; labels=[]
 for el in t.xpath('//body//*[self::li or self::p or self::div or self::h1 or self::h2 or self::h3 or self::h4 or self::span or self::dd or self::dt or self::figcaption or self::strong or self::img or self::address or self::b or self::a]'):
  lineage=[el]+list(el.iterancestors())
  marks=' '.join((n.get('class','')+' '+n.get('data-testid','')+' '+n.get('data-test-id',''))for n in lineage if n.tag not in ('body','html'))
  if re.search(BADTEXT,marks):continue
  tx=norm(el.get('alt') or ' '.join(el.itertext()))
  if not tx or len(tx)<3 or re.search(r'(?:@|https?://|[+][0-9]{2,3}\s*[0-9]{5,}|\b(?:email|login|cookies|terms of use|profile|wishlist|newsletter|travel insurance|customer support)\b)',tx,re.I):continue
  if len(tx)<130 and re.match(score,tx) and tx not in ratings:ratings.append(tx)
  if re.search(r'(?i)(?:review|customer|user-[nN]ame|activity-card|shop-card|reviewer|modal|booking-widget|drawer|site-footer|breadcrumbs|nav-dropdown|related|similar|more-card|recent|gallery|people-also|carousel|upsell|listing|recommendation|other-product|package-card|app-banner|footer|navigation|page-menu|image-slider)',marks):continue
  if el.tag=='a' and '-s' in el.get('href','') and re.search('-s[0-9]+',el.get('href','')):labels.append(tx[:115])
  if len(tx)>320:
   if el.tag not in ['div','li','p'] or len(tx)>15000:continue
   tx=norm(' '.join(el.xpath('./text()')))
   if len(tx)>3000 or len(tx)<12:continue
   parts=re.split(r'(?<=[。！？])|(?<=[.!?])\s+|[•●]|\s*\|\s*',tx)
  else:parts=[tx]
  for line in parts:
   line=norm(line)
   if not 3<=len(line)<=300 or line in snippets:continue
   if re.search(choose,line) or re.search(cjk,line) or re.search(TAGS,line) or el.tag in ['h2','h3','h4','figcaption','address']:snippets.append(line)
 if 'getyourguide.com' in d['url']:
  descriptions=[]
  for tag in t.xpath('//body//h2|//body//h3|//body//h4'):
   title=norm(' '.join(tag.itertext())).lower()
   if title not in ('full description','meeting point','location','highlights','experience','the experience','know before you go','itinerary','full description','about this activity','activity provider','where to meet','important information','what you can expect'):continue
   for container in list(tag.iterancestors())[:3]:
    tx=norm(' '.join(container.itertext()))
    if len(tx)>4800 or re.search(r'verified booking|review|rated|[+]\d{2,3}[- 0-9]+|\d+@|https?://|[0-9]{3}[ -]?[0-9]{3}[ -]?[0-9]{3}',tx,re.I):break
    if len(tx)<len(title)+13:continue
    if title in ('full description','meeting point','location','know before you go','itinerary'):
     chosen=[v for v in re.split(r'(?<=[.?!])\s+',tx) if re.search(choose+'|'+TAGS.replace('(?i)','')+'|[0-9]{2,5}|[丂-龟]|night|village|bao|jiao|taste|beer|flavor|jelly|alcohol|baijiu|brush|stroke|art|make|local|noodle|meet|bar|point|activity|walk|grill|roast|meat|snack|bread|sandwich|pastry|bun',v)]
     descriptions.extend([v[:280]for v in chosen[:10]if len(v)>9])
    break
  d['program_details']=list(dict.fromkeys(descriptions))[:25]
 selected=[]
 for v in snippets:
  if any((v!=a and a in v and len(a)>.35*len(v) and len(v)<160) for a in snippets) and any(a!=v and a in v and v.startswith(a) and v[len(a):].strip()in snippets for a in snippets):continue
  if v not in selected:selected.append(v)
 d['scores']=ratings[:12];d['listed_provider']=list(dict.fromkeys(labels))[:6]
 d['visitor_facts']=selected[:145]
 d['summary']=norm(' '.join(t.xpath('//meta[@name="description"]/@content')))[:260]
def process(t,d,pub,mode):
 c=mode[:2]
 detail=mode.endswith('doc')
 d['city']=c;d['category']='detail'if detail else 'directory'
 labels(t,d,c)
 schema(t,d,detail)
 if detail:
  pubfacts(t,d)
  from scrub import clean
  clean(d)
  from venueproof import extra
  extra(t,d)
  review_sources=[]
  for x in t.xpath('//body//*[self::div or self::span or self::a or self::p or self::li or self::h3 or self::h4 or self::strong or self::button]'):
   mk=' '.join(str(x.get(q,''))for q in ['class','aria-label','title'])
   if re.search(BADTEXT,mk):continue
   tx=norm(' '.join(x.itertext()))
   if not tx or len(tx)>145 or '@' in tx or '***' in tx:continue
   if re.search('(?i)tripadvisor|viator|getyourguide|google (?:review|rating)|ratings? from|reviews? from|public reviews|third.party|verified reviews|review sources|other platforms|travel partners|external reviews|partner reviews|local provider review|來源|评价来自|評價來自|用戶評價|合作夥伴|其他平台|第三方|評價由|驗證評價|真實評價|評論來自|本平台|其他網站|跨平台|真實評論|站外|平台評分|外部評價|評價說明',tx):
    if tx not in review_sources:review_sources.append(tx)
  d['rating_attribution']=review_sources[:12]
  if review_sources:print('attribution',str(review_sources[:3])[:245])
  print('pair' ,[(s.get('sku'),s.get('rating'),s.get('address'))for s in d['schema'][:1]],'display',d['scores'][:1],'facts',len(d['visitor_facts']))
 else:
  print('directory figures',len(d['related']),len(d.get('card_labels',[])),len(d.get('card_data',[])),len(d['schema']))
  high=[]
  for itm in d['schema']:
   rt=itm.get('rating') or {}
   try:n=float(rt.get('ratingCount')or rt.get('reviewCount')or 0)
   except (ValueError,TypeError):n=0
   if n>=70 and re.search(TAGS,itm.get('name','')):high.append((itm.get('name',''),rt.get('ratingValue'),n))
  for itm in d.get('card_data',[]):
   if (itm.get('rating_count')or 0)>=70 and re.search(TAGS,itm.get('name','')):high.append((itm.get('name',''),itm.get('rating_star'),itm.get('rating_count')))
  high.extend((v[:52],r[1],(int(float(r[2].replace(',','').replace('K',''))*(1000 if 'K'in r[2] else 1))))for k,v in d.get('card_labels',{}).items()if (r:=re.search(r'([0-5][.]?[0-9]?)\s*/\s*5\s*\(([0-9.K,]+)\)',v)) and re.search(TAGS,v+k))
  gate={'ky':198,'os':165,'ty':198,'hk':165,'sg':297}.get(c,80)
  print('high',str(list(dict.fromkeys((q[0],float(q[1]),int(q[2]))for q in high if q[2]>=gate and float(q[1])>=4.3))[:6])[:435])
