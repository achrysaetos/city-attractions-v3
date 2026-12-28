def bobby(n):
 stops=[]
 for el in article(n).xpath('//article/div[.//p]'):
  t=string(el)
  if t.startswith("重點整理"):continue
  for h,loc in re.findall(r'^(.*?) 地址 (.*?) \( 地圖',t):
   if '流動販售'in loc:continue
   assert len(h)<=28 and len(loc)<=55,(h,loc)
   stops.append((h,loc))
   if '福成元記 地址' in t:stops.append(('福成元記','香港西營盤正街40號'))
 return stops
G(14,'F',bobby(14),lang='zh-Hant',take='All 27 fixed-address entries',note='Mobile ice-cream truck has no reliable fixed location. Headline says 2027. Published in 2026.')
G(15,'F'*15+'R'+'F'+'R'*5,bobby(15),lang='zh-Hant',take='Named shops and food stops in the address cards, excluding generic supermarket products',note='Headline says 2027. Published in 2026.')
G(16,'SESEA EASA S S S E E A R E S S A A A A A E E A S','香港太平山|香港海洋公園|大館|香港摩天輪|蘭桂坊|中環半山扶手電梯|石板街（砵典乍街）|嘉咸街壁畫|春秧街街市|怪獸大廈|西環泳棚|維多利亞港|幻彩詠香江|張保仔號|星光大道|海港城|香港樂高探索中心|M+博物館|香港故宮文化博物館|旺角|女人街|波鞋街|金魚街|廟街夜市|香港迪士尼樂園|昂坪360|昂坪市集|天壇大佛',lang='zh-Hant',take='Twenty numbered recommendations with components separated where named',note='Headline says 2027. Published in 2026. Observe residential privacy at the photo spots.')
omit('17 23','Home pages.')
omit('18','Launch calendar only.')
omit('12 20 25 27-29','Individual venues, not guides.')
omit('13','Reader promotion included.')
omit('21','International pizza selection not prioritised after broader food search.')
HHroot='//div[starts-with(@class,"post-content ")]'
def hubfood(n,**kw):
 heads=[h.split(' — ')[0]for h in cc(n,HHroot+'//h2|'+HHroot+'//h3') if ' — 'in h]
 paragraphs=cc(n,HHroot+'//p')
 rows=[t for t in paragraphs if (' | +'in t if n==26 else re.search('Where:|Location:',t))]
 assert len(heads)==len(rows),(n,heads,rows)
 places=[]; aliases={}
 for i,(h,t) in enumerate(zip(heads,rows),1):
  a=re.split('Where:|Location:',t)[-1]
  a=re.split(r'Contact:|📱| \| \+',a)[0].strip().replace(' | ',' / ')
  if n==24 and h=='Timur':a='Kennedy Town, article street address conflicts'
  m=re.search('Chinese Name: (.*?) Price:',t)
  if m:aliases[i]=h+' · '+m[1]
  places.append((h,a))
 G(n,'F',places,alt=aliases,**kw)
for _n in (19,22,24):hubfood(_n)
hubfood(26,note="Historical guide for Ramadan. Verify menus, halal status and opening dates directly.")

def h1(n):
 return cc(n,'//h1')[0]
def sassy_cards(n):
 for line in cc(n,'//article//p'):
  if ' , 'in line and re.search(r',\s*(?:Hong Kong|\d{4} \d{4})',line):
   place,detail=line.split(' , ',1)
   if len(place)>68:continue
   detail=re.split(r',\s*(?:Hong Kong|\d{4} \d{4})',detail)[0].strip(' ,')
   if detail and len(detail)<124:yield place,detail
cz=list(sassy_cards(11));assert len(cz)==28,cz
cz[20]=('Cheung Chau Theatre Multicultural Park',cz[20][1])
G(11,'F'*18+'ESSSSSS'+'SE S R E A R R',cz[:18]+terms('Cheung Chau Family Trail|Mini Great Wall|Cheung Po Tsai Cave|North Lookout Pavilion|Kwun Yam Beach|Tung Wan Beach|Pak Tso Wan Beach')+cz[18:26],take='Main food entries, beaches, hike, attractions and shops',note='The old cinema reopened as a cultural park. No hotel stays or generic bike rental.')
G(135,'E','Attic V Climbing Gym|Keep Climbing|Project_Climb & Boulder HK|The Player Climbingym|YMCA King’s Park Centenary Centre|Hong Kong Climbing Park|Just Climb',loc=['Shop E, Derrick Industrial Building, 49 Wong Chuk Hang Road','Unit 6, 2/F, Wayson Commercial Building, 28 Connaught Road West, Sheung Wan','Room 11, 2/F, Metro Centre (I), 32 Lam Hing St, Kowloon Bay','Lai Chi Kok Bay Garden, 272 Lai King Hill Rd','22 Gascoigne Road, Yau Ma Tei','Level 2, Belair Gardens Shopping Arcade Phase 2, 52 Tai Chung Kiu Road, Sha Tin','Multiple locations including San Po Kong and Tuen Mun'],alt={3:'Project Underscore'},title=h1(135),note="Check one-off access, instruction, age limits and reservations with each gym.")
def hubfree():
 d=cc(152,HHroot+'//h3');assert len(d)==52
 items=[];types=''
 def push(t,x):
  nonlocal types
  v=terms(x)
  types+=t*len(v) if len(t)==1 else t
  items.extend(v)
 for i,s in enumerate(d,1):
  if i==6:push('AS','Wan Chai Harbourfront|Tamar Park')
  elif i==7:push('A','Sai Ying Pun Waterfront')
  elif i==25:push('S','Blue House|Hong Kong House of Stories')
  elif i==27:push('SE','Tsui Sing Lau Pagoda|Ping Shan Heritage Trail')
  elif i==28:push('S','Old Mental Hospital Facade')
  elif i in (32,33):push('S',s.split(' and '))
  elif i==36:push('S','Hong Kong Park|Edward Youde Aviary')
  elif i==42:push('S','Tai Lam Chung Reservoir|Thousand Islands Viewpoint')
  elif i==44:push('S','Ng Tung Chai Waterfalls|Shek O|Repulse Bay|Cheung Sha')
  elif i==47:continue
  elif i==48:push('A','Temple Street|Ladies’ Market|Flower Market')
  elif i==51:push('AS','Peng Chau|Leather Factory')
  else:push('A' if i in (1,23,24,49,50,52)else 'E' if i in (3,5,39,43,45)else 'S',s)
 G(152,types,items,title=h1(152),take='Named featured stops, separating joint entries and including the three beach suggestions',note='Check booking and whether entry is free on your date. Street art across districts was too broad for a pin. The closing section reports the end of the nightly light show.')
hubfree()
M(168,'S',HHroot+'//h2',title=h1(168),take='Main architectural subjects, including residential and office exteriors',note='An exterior lead is not evidence of indoor public access or a currently operating observation deck.')
G(174,'AESSSAF','Sok Kwu Wan|Lamma Island Family Trail|Tin Hau Temple|Kamikaze Cave|Hung Shing Yeh beach|Yung Shue Wan village|Lamma Grill',loc={3:'Sok Kwu Wan',7:'Yung Shue Wan'},note='Older article used for the durable walking route. Recheck ferry timetables and restaurant status.')
G(150,'ESEEEEEEEEEEEESS','香港樂高探索中心|香港科學館|將軍澳中心分店|沙田新城市廣場旗艦店|Super Sports Park|香港挪亞方舟|NAMCO運動遊樂競技場 SPORTAINMENT ARENA|Epic Land歷奇王國|The Big Things|香港迪士尼樂園|香港海洋公園|將軍澳單車公園|大白灣沙灘|大棠有機生態園|嘉道理農場暨植物園|迪欣湖',lang='zh-Hant',alt={3:'Kiztopia 將軍澳中心分店',4:'Kiztopia 沙田新城市廣場旗艦店'},loc=['尖沙咀梳士巴利道18號 K11 MUSEA B131-133','尖沙咀東部科學館道2號','唐德街9號將軍澳中心 G35-40','沙田新城市廣場1期 LB08-09','大角咀海輝道18號銀海坊 G03、G05','馬灣珀欣路33號','九龍灣德福廣場二期5樓501A號舖','啟德承啟道38號啟德零售館2號館4樓','荃灣白田壩街45號南豐紗廠2樓204-207號','大嶼山','黃竹坑海洋公園道','將軍澳寶康路105-107號','愉景灣海馬徑37號','元朗大棠路','大埔林錦公路'],take='Indoor and outdoor play destinations, excluding stays',note="Epic Land has a new address in Kai Tak despite the Discovery Bay heading.")
G(153,'EFEEE','Yardley Brothers Craft Brewery|Plantation Tea Bar|Two Moons Gin Distillery|Perfume Trees Gin|Deadman Brewery',loc=['G/F, Wing Hang Industrial Building, 13 Kwai Hei St, Kwai Chung','18 Po Tuck St, Shek Tong Tsui','Unit 9A, Kut Shing Building, 8 Kut Shing St, Chai Wan','Unit 301, The Mills, 45 Pak Tin Par St, Tsuen Wan','2B, Lee Chung Industrial Building, 7 Tsat Po St, San Po Kong'],title=h1(153),note='The brewery visits, private distillery tours and tasting classes require checking dates and reservations. Adults only for alcohol.')
G(161,'F','Islam Food|Islamic Centre Canteen|Wai Kee',loc=['33-35 Tak Ku Ling Rd, Kowloon City','5/F, 40 Oi Kwan Road, Wan Chai','Shop 5, Bowrington Road Cooked Food Centre, 21 Bowrington Road, Wan Chai'],title=h1(161),note='Check current certification with each restaurant.')
G(169,'E','Peel Fresco|Lost Stars Livehouse Bar & Eatery|Salon Number 10|The Fringe Club|Visage One|Sense 99|DarkSide',loc=['','Square Mile, 11 Li Tak St, Tai Kok Tsui','10號 Arbuthnot Rd, Central','2 Lower Albert Road, Central','G/F, Po Lun Building, 93 Hollywood Road, Central','2/F, 99F Wellington St, Central','Rosewood Hong Kong, 18 Salisbury Rd, Tsim Sha Tsui'],tier='Reference',title=h1(169),note='2021 live music listings only. Locations and programming need fresh verification.')
G(175,'A','Star Ferry Pier Central|Mei Foo Farm Fest|Mapopo Community Farm|Tai Po Farmers’ Market|Lai Chi Wo Farmers’ Market|Sai Kung Weekend Organic Farmers’ Market',loc=['Pier No. 7','Kwai Chung Road Flyover at Mei Foo Sun Chuen Phase 2','Ma Shi Po Village, Fanling','12 Tai Po Tai Wo Road, Tai Po','Lai Chi Wo Village plaza','Sai Kung Promenade'],take='Physical markets only',tier='Reference',title=h1(175),note='2021 listings. Verify market days and whether markets are still running.')
omit('132','Parked site.')
omit('144','Shenzhen is outside the Hong Kong SAR.')

hh_old='Older neighbourhood guide. Verify opening times, programme dates and branch locations.'
G(178,'A EEEEEE EEE FFFFFFFFFF RRR','Sai Kung Town Centre|Ah Kwok Watersports|Blue Sky Sports Club|Wake Plus|Sai Kung Scuba|Splash|Ham Tin Speedboat|Ham Tin|Sharp Peak|Three Fathoms Cove|Pepperoni’s|Chuen Kee Seafood Restaurant|Yau Ley|Saigon Pho|Bakso|2084|Turtle By The Sea|Padstow|Little Cove|NN Coffee|BeCandle|Raymond Deli Club|Kidnapped Bookshop',loc=['','Tai Mong Tsai Road','Sha Ha Road','Sai Kung','Sai Kung','Sai Kung','Ham Tin','Hike','Hike','Kei Ling Ha Hoi','1592 Po Tung Road','87–93 Man Nin Street','Lot 359, Sha Kiu Tsuen, Leung Shuen Wan','Shops 2 and 16, Sai Kung Building, 42-56 Fuk Man Road','9 Wan King Path','5 Sha Tsui Path','Sai Kung Waterfront','112 Pak Sha Wan','Shop 1 & 2, G/F, Siu Yat Building','47 See Cheung St','102 Man Nin Street','28 Man Nin St','7 Man Nin Street'],title=h1(178),note=hh_old+' Water activity providers without a launch point need location confirmation.')
G(182,'SSS FFFFFFFF A R','Blue Rope-Drawn Ferry Bridge|Yeung Hau Temple|Tai O Heritage Hotel|Tai O Bakery|Tai O Store|Tai O Fei Mao Li|Tai O Lookout|NAK Kafé|Tai O Tea Shop|Tai O Banyan Tree café|Solo Café|Tai O Market|Global Tribe aka EARTH.er',title=h1(182),loc=['Tai O','Tai O','Heritage building only','66 Kat Hing Street','68 Tai O Wing On St','67 Kat Hing St','14 Shek Tsai Po St','20 Tai O Wing On St','111 Shek Tsai Po St','68 Kat Hing Street','86-88 Kat Hing Street','Tai O Market Street','83 Kat Hing Street'],take='Named onshore visits only, excluding generic boat rides',note=hh_old)
G(186,'SSSSEE'+'F'*9+'R'*5,'Fire Dragon Heritage Centre|The Shophouse|Lin Fa Temple|Haw Par Mansion|Papabubble|van der Bloom LAB|Bing Kee|Chin Jor Fan Tong|Elementary|Sushi Shin|Plumcot|Cookie Vission|Fineprint|Buddy Bar & Cafe|Maka Hiki|One Of A Kind|The Plant of Devil|Moon of Silence|Kanamoto Hardware|The Minimal',title=h1(186),loc=['12 School Street','4 Second Lane, by appointment','Lily Street','15A Tai Hang Road','34 Tung Lo Wan Road, candy workshop','1/F, Little Tai Hang, 15A Lin Ka Fung Street East, by appointment','5 Shepherd Street','39 Sun Chun Street','15-16 School Street','Shop 1-2, Wing Hing Court, 110-114 Tung Lo Wan Road','10A Sun Chun St','Shop D, 6 Wun Sha St','1 Lily Street','22 School Street','2/F, Little Tai Hang, The Corner House, 98 Tung Lo Wan Road','9A Sun Chun Street','4 Sun Chun Street','36 Sun Chun Street','30B Wun Sha Street','38 Sun Chun Street'],note=hh_old+' The mansion’s former music project is not counted as a separate visit.')
def kennedy():
 places=[('Belcher Bay Harbourfront','Kennedy Town')];types='A'
 for t in cc(190,HHroot+'//p'):
  if not t.endswith(')') or len(t)>152 or ' ('not in t:continue
  name,addr=t[:-1].split(' (',1)
  if name in ('Hong Kong Dog Rescue','The Wilshire Bar'):continue
  cat='SAEFFFFFFFFRRR'[len(places)-1]
  places.append((name,addr));types+=cat
 assert len(places)==15,places
 G(190,types,places,title=h1(190),take='Waterfront and addressed main stops, excluding the rescue centre and a bar marked closed',note=hh_old)
kennedy()
G(194,'A'*8+'R','Temple Street Night Market|Mong Kok|Fa Yuen Street|Dundas Street|Causeway Bay|Jardine’s Crescent|Cannon Street|Sham Shui Po|Tai On Court Arcade',take='Named locations from the street food districts section',note='Most foods are described generically. Recorded the streets to explore rather than inventing vendor names.',title=h1(194))
omit('202 205 206','Foods rather than identifiable destinations.')
omit('210','Includes a paid collaboration.')
def hub_cards(n,t,pat,**kw):
 headings=[s.split(' — ')[0] for s in cc(n,HHroot+'//h2|'+HHroot+'//h3')if ' — 'in s]
 loc=re.findall(pat,' '.join(cc(n,HHroot+'//p')),re.I)
 assert len(headings)==len(loc),(n,headings,loc)
 assert all(len(x)<175 for x in loc),(n,loc)
 G(n,t,headings,loc=loc,title=h1(n),**kw)
hub_cards(198,'F','Address: (.*?) Opening Hours:',note='A 2024 editorial selection. Treat award language and addresses as historical.')
hub_cards(208,'R','Location: (.*?) ☎')
hub_cards(216,'F','Location: (.*?) Contact:',note='A 2024 dining list. Check current status.')
G(212,'EESS E A A A E A A S S F F E E E E E','The Peak|Peak Tram|Mount Austin Playground|Victoria Peak Garden|The Rickshaw Bus|Avenue of Stars|Tsim Sha Tsui Promenade|Temple Street Night Market|Hong Kong Observation Wheel|Ladies Market|Fa Yuen Street|Monster Building|Braemar Hill|Sun Hing Restaurant|Black 19 Doggie’s Noodle|808 Board Game|Maple Tree Boardgame and Party|Splash Hong Kong|Sai Kung Scuba|Diving Express',loc={1:'Walk via Old Peak Road and Mount Austin Road',5:'Central Ferry Pier 7',12:'Quarry Bay',14:'Kennedy Town'},alt={15:'Block 18 Doggie’s Noodle (uncertain source spelling)'},title=h1(212),take='Sample of identifiable evening stops, excluding generic activities',note='Check provider launch points and age restrictions. A light show claim is contradicted by the publisher’s later G152.')
M(214,'F',HHroot+'//h2',r='1-17',title=h1(214),note='2023 speakeasy list. Many addresses are intentionally withheld. Use as brand-level leads only.')
G(183,'F','Queen Street Cooked Food Market|Bowrington Road Cooked Food Centre|Fa Yuen Street Market Cooked Food Centre|Kowloon City Market Cooked Food Centre|Yue Wan Market Cooked Food Centre|Nam Long Shan Road Cooked Food Market|Mui Wo Cooked Food Centre',loc=['38 Des Voeux Rd W, Sheung Wan','21 Bowrington Rd, South Block','Fa Yuen St, Mong Kok','102 Nga Tsin Wai Rd, Kowloon City','33 Yee Fung St, Chai Wan','1 Nam Long Shan Rd, Wong Chuk Hang','Mui Wo, Lantau Island'],title=h1(183),note='Older guide to the food centres, excluding individual stalls. Verify any renovation moves.')
G(191,'F','Temple Street Spicy Crabs|Manakamana Nepali Restaurant|Foodtrip Bedana’s Filipino Restaurant|Tsui Wah|Tiger Sugar',loc=['210 Temple Street','165 Temple Street','113 Woosung Street','77 Parkes Street','70 Parkes Street'],tier='Reference',title=h1(191),note='Historical, with location conflicts against more recent Jordan listings. The old Manakamana address differs from G081.')
G(195,'A','Sai Yeung Choi St|Ladies’ Market|Soy St|Fuk Wa Street|Temple Street|Nanking Street|Jardine’s Bazaar|Cannon Street|Lockhart Road',title=h1(195),take='Named streets in the final neighbourhood guide',note='The article explicitly places food in areas rather than identifying established vendors.')
G(199,'R','Eslite bookstore|Hong Kong Book Centre|Kelly & Walsh|JP Books (Central)',title=h1(199),loc=['8-10/F, Hysan Place, 500 Hennessy Road, Causeway Bay','On Lok Yuen, 25 Des Voeux Road, Central','Shop 216, Pacific Place, 88 Queensway, Admiralty','9 Queen Victoria St, Central'])
omit('179','Ordering tips without enough fixed venues.')
omit('187','2020 restaurant names at odds with more recent reports.')
omit('134 143 151 159 167 173 177 181 185 189 193 197','Topic or neighbourhood feed containing many separate posts.')
omit('201','Tenant list mixed with commercial launch material.')
def weekend(n,names):
 loc=re.findall(r'地址：(.{2,43}?)(?:\s+\(地圖按此|\s+營業時間|\s+電話：)',string(article(n)))
 assert len(loc)==len(terms(names)),(n,loc)
 G(n,'F',names,lang='zh-Hant',loc=loc,title=h1(n))
weekend(204,'初麥手作烘焙|33 Cubread|Truffle BAKERY|MERCI MONCHER|君蘭麵包廠|Hashtag B|Bakehouse|James Bonbon Cafe|快樂順景冰室|AOZORA Bakery')
weekend(207,'L’antico Gelato|睡飽吃吃|The Ice Cream & Cookie Co|Liz & Tori|Tokachi Milky|Snack Baby Gelato|TOZZO|Gelato Messina|Hello Molly Gelato|sundazed')

