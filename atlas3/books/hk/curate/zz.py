
def oas(n,t,names,coords,tr,alt):
 G(n,t,names,lang='zh-Hant',loc={1:coords},alt={1:alt,**({4:'大浪灣 西貢 Sai Kung Tai Long Wan'}if n==407 else {7:'大浪灣 石澳 Big Wave Bay Shek O'}if n==434 else {5:'炮台山 Devil’s Peak'}if n==421 else {})},take='Through-route plus selected destinations described along it, not every waypoint or stage',note=tr+' Check transport, conditions and official trail guidance for individual sections. The writer uses independent distance estimates.')
oas(407,'E S S S S S E E','麥理浩徑|萬宜水庫|浪茄灣|大浪灣|九龍水塘|城門水塘|針山|大帽山','北潭涌 → 屯門','Ten sections. This 大浪灣 is the one in Sai Kung.','MacLehose Trail 麥理浩徑')
oas(421,'E E E E S E E S E E','衛奕信徑|孖崗山|紫羅蘭山|渣甸山|炮台山|五桂山|九龍坑山|鶴藪水塘|八仙嶺|橫七古道','赤柱峽道 → 鰂魚涌 / 藍田 → 南涌','Ten sections with a harbour crossing between 2 and 3. 炮台山 refers to the former military site above Lam Tin.','Wilson Trail 衛奕信徑')
oas(434,'E S E E S E S','港島徑|薄扶林水塘|渣甸山|畢拿山|大潭水塘|龍脊|大浪灣','山頂 → 大浪灣','Eight sections. Stage 5 shares a stretch with Wilson Trail stage 2. This 大浪灣 is near Shek O.','Hong Kong Trail 港島徑')
oas(445,'E E E S S A S S S','鳳凰徑|大東山|鳳凰山|天壇大佛|龍仔悟園|大澳|分流 炮台|石壁水塘|貝澳','梅窩碼頭 → 梅窩碼頭','Twelve sections. Check garden and heritage access.','Lantau Trail 鳳凰徑')
G(394,'S E S E A S','紅花嶺郊野公園|紅花嶺郊遊徑|紅花寨觀景點|蓮麻坑郊遊徑|蓮麻坑村|麥景陶碉堡',lang='zh-Hant',take='Two complementary hikes, their country park and distinct landmarks',note='Check the current frontier access rules and designated trails. The article’s old projected mine reopening is not taken as confirmation.')
def district(n,t,names,**kw):
 G(n,t,names,take='District text only, excluding the directory of spots',**kw)
district(410,'S S R E A','Lantau Link Viewing Platform|Chun Kwan Temple|Maritime Square|Wo Yi Hop Road Golf Driving Range|Lai King Hill Road',loc=['Tsing Yi','Tsing Yi','Tsing Yi','Kwai Chung','Sunset views over the container terminals'],note='Suggested day from Tsing Yi sightseeing to golf and a public sunset viewpoint.')
district(423,'S S S S S S A S','Hau Ku Shek Ancestral Hall|Liu Man Shek Tong Ancestral Hall|Tang Chung Ling Ancestral Hall|Pang Ancestral Hall|Lau Shui Heung Reservoir|Hok Tau Reservoir|Lai Chi Wo Village|Yan Chau Tong Marine Park',note='Check access to clan property. Arrival does not confer permission to enter.')
district(436,'A A A S A S','Tsing Chuen Wai|Lung Kwu Tan|Hong Kong Gold Coast|Thousand Islands Lake|Sam Shing Hui|T·PARK',loc={4:'Tuen Mun'},note='Check public access, in particular T·PARK booking and village privacy.')
omit('393','District history with a short recapitulation of widely covered Kowloon stops.')
omit('383 404 419','Mostly directory content rather than editorial neighbourhood guides.')


G(391,'S S S S S S S S S A S S E E A S E S A E','Kam Shan|Lion Rock|Shing Mun Country Parks|Long Falls|Hong Kong Wetland Park|Tung Chung Fort|Hong Kong Global Geopark|High Island|Yau Ma Tei Theatre|Lamma Island|Power Station Beach|Victoria Peak|Peak Tram|Lugard Road|Wan Chai|Tamar Park|Wan Chai Heritage Trail|Pak Tai Temple|Star Street Precinct|Central-Mid-Levels walkway',by='Matthew Kinsey',date='2018-07-01',changed='2021-05-03',loc={4:'Tai Mo Shan',8:'Coastal rock columns',18:'Wan Chai'},alt={1:'Kam Shan Country Park',2:'Lion Rock Country Park',3:'Shing Mun Country Park',20:'Central–Mid-Levels Escalator'},take='Enduring destinations from the wildlife, geology, culture and street walks. Excludes the old comics venue and generic wildlife excursions.',note='Historic article. Check Yau Ma Tei performances, country park access and heritage opening times.')
G(409,'E S A E F F F F E A S S E A F F F F','East Coast Boardwalk|Trio Beach|Yim Tin Tsai|Goofy Waves Watersports Club|Bakehouse|Clan & Company|Argo|Sugar|Beat Friday|WestK|M+ Museum|Hong Kong Palace Museum|Xiqu Centre|Peel Street|Right Side Up|Bourke’s wine bar|Kinsman|Yardley’s Taproom',by='Lee Cobaj',title=cc(409,'//h1')[0],date='2026-05-23',changed='2026-05-18',loc={2:'Sai Kung',3:'Sai Kung',4:'Sai Kung',5:'Multiple branches',9:'Cantopop events at changing venues',10:'Ferry from Central Ferry Pier No.9',13:'WestK, Cantonese opera',15:'Peel Street area',16:'Peel Street area',17:'Peel Street area',18:'Peel Street area'},take='Locations, sailing provider, bars and named music series, excluding the June festival',note='The music series moves. Check its programme, ferry service and summer beach transport. Page metadata places the modification before publication.')
omit('432','Very brief Western summary with wet market and dried goods streets. Stronger district features available.')

def outtown():
 lp=ula(400)
 ulg(400,'E S A S S E S F F F F',ulh(400)[:7]+ulh(400)[8:],loc=lp[:5]+['深水埗']+lp[5:],take='Sham Shui Po playground, library, specialist street, heritage, hill and four neighbourhood meals',note='Check whether the service reservoir requires advance registration.')
 a=ula(416)
 b=[deindex(x.split('｜')[-1])for x in cc(416,ulpath+'//h3')if re.search('｜[0-9]',x)]
 r=[1,2,3,4,5,7,8,9,10,12,15,16,17,18,19,20,21,22,23]
 assert len(b)==23
 ulg(416,'S A S E E E E E E E F F R F F F E A S',[b[k-1]for k in r],loc=[a[k-1] if k not in (7,8,9,10,12)else a[k-2]for k in r],take='Yuen Long reservoir, coast, seasonal gardens, activities, neighbourhood food, gifts and Kam Tin village stops',note='Check seasonal availability and transport. Any linked vouchers are excluded.')
 ulg(441,'S E R S S A E',ulh(441)[1:],loc=ula(441),alt={1:'屏山天水圍圖書館'},take='Tin Shui Wai public spaces, farm, retail and Lau Fau Shan')
 ulg(450,'S S S E S A A A R E','屯門公園|T．PARK|湖山遊樂場|Kingdom|大欖涌水塘（千島湖）|三聖墟海鮮市場|屯門碼頭海濱長廊|屯門黃金海岸|V city|種籽射箭',loc={2:ula(450)[0],4:ula(450)[1],10:'香港屯門新安街2號富益商業大廈12樓全層'},take='Tuen Mun parks, market, waterfront, shopping and indoor activities. Roadside photo stops and firing range vicinity omitted.',note='Check reservations for T·PARK, archery and indoor play.')
 ulg(456,'E','Mush|Playback Concept|asOne|Obellery|Dawn Jewellery|Spark Metal',loc=ula(456),take='Six jewellery and metalworking workshops. Confirm class and location when booking.')
 adr=re.findall('地址 地址 ：(.{2,35}?)(?= 開放時間| 交通| 錦上路|（| \\（)',string(article(461)))[:11]
 assert len(adr)==11,adr
 ulg(461,'A A R A R E E E F F','錦田紅磚屋|錦田壁畫村|盈匯坊|吉慶圍|比比書屋|靖思堂|元朗菠蘿園農莊|Ninja Force|雅閑泰 Elegant Thai|CP Cafe',loc=adr[:9]+[adr[10]],take='Kam Sheung Road markets, villages, local businesses, archery, farm and family visits. Excludes a rental-only venue.',note='Check market days and public registration for kyudo. Respect the walled village.')
outtown()
omit('429','Family and indoor play coverage overlaps other articles from this publisher. Includes several lodging offers.')
whguide(440,r='4 6 8-12 14-16',note=wkold,take='Local restaurants, snacks and market food. Two businesses shown with the same north centre unit omitted.')
def sheungshui():
 cards=wkraw(449)
 cards.insert(2,('城記飯店','上水石湖墟市政大廈2樓18號舖'))
 cards.insert(7,('麵包秀','上水新康街72號地舖'))
 G(449,'F',cards,title=h1(449),lang='zh-Hant',take='Sheung Shui including three distinct municipal market units',note='Check current tenants before visiting.')
sheungshui()
whguide(455,r='1-4 6 8-10',take='Kwai Fong independent sweets, cafés and a selection of shopping centre dining. Conflicting entries for Metroplaza 240–243 omitted.',note=wkold)


def bookshops():
 n=452
 names=[x for x in cc(n,HHroot+'//h2|'+HHroot+'//h3')if not x.startswith('The best')]
 loc=re.findall('Address: (.{1,145}?) Contact:',string(article(n)))
 assert len(names)==len(loc)==15
 loc[1]='79 Lai Chi Kok Road, Prince Edward'
 G(n,'R',names,title=h1(n),loc=loc,take='Secondhand, children’s, design and specialist bookshops',note='2024 selection. Confirm relocations and surviving outlets before a special trip.')
bookshops()
loc431=re.findall("Address: (.{1,145}?) Contact:",string(article(431)))
loc431.insert(8,"Waterloo Road, Yau Ma Tei, Kowloon")
hub(431,'S S S S S S S S A A S S S',13,detail=dict(enumerate(loc431,1)),note='Architecture and public landmarks. Verify controlled entry, restoration work and tours. Hotels and a club appear for architectural interest only.')
omit('418','Mostly repeats covered market streets.')
omit('443','Aged play centre list with closed entries.')
omit('458 463','Many online-only retailers. More useful specialist shopping routes selected instead.')
omit('398 414','2019–21 retail developments. Tenant and activity lists are dated.')
def museums():
 a=re.findall('Address: (.+?)(?= Hours:| Admission:)',' '.join(cc(427,'//article//div[contains(@class,"entry-content__text")]')))
 a[4]='10 Salisbury Road, Tsim Sha Tsui'
 assert len(a)==10
 M(427,'S','//article//div[contains(@class,"entry-content__text")]//h2|//article//div[contains(@class,"entry-content__text")]//h3',r='1-9',loc=a[:9],take='Nine museums, omitting the final entry under maintenance at publication.',alt={2:'Hong Kong Science Museum',6:'Flagstaff House Museum of Tea Ware'},note='2021 guide used for permanent museums. Verify gallery closures, exhibit moves and reopening dates.')
museums()
def huold(n,num):
 shops=[re.split(r', (?:Hong Kong|p\.)',re.sub(' ,',',',x))[0].split(', ',1)for x in cc(n,hbase+'//p')if len(x)<209 and ('Hong Kong' in x or 'p. 'in x)][:num]
 assert len(shops)==num
 return shops
honey(454,'A RRRRRR',[('Hong Kong Flower Market','Mong Kok')]+huold(454,6),take='Market plus six specialist garden, flower and orchid shops')
honey(475,'R',huold(475,13),take='Record shops from Sham Shui Po to Lamma',note='2024 feature. Check current locations and opening days for upstairs shops.')
honey(478,'R',huold(478,18),take='Eighteen named shopping centres including suburban and community malls, with street addresses')
honey(426,'S',honey_base(426,12),take='Public libraries, including western districts, eastern Kowloon and outer islands')
def neig():
 z=honey_base(439,13)
 z[4]=(z[4][0],z[4][1].replace('Ask for Alonzo, ',''))
 honey(439,'F'*10+'SAA',z,note='Respect residential privacy at Yick Cheong Building. Tong Chong Street Market is not a daily market.')
 h=honey_base(448,11)
 h.extend([('Sai Wan Swimming Shed','Victoria Road, Mount Davis'),('Mount Davis Fort','Mount Davis'),('Belcher Bay Promenade','Kennedy Town'),('Lo Pan Temple','15 Ching Lin Terrace, Kennedy Town'),('Belcher Bay Park','Praya, Kennedy Town')])
 honey(448,'F'*11+'SSASS',h,note='The swimming shed is a heritage and viewpoint lead. Check weather and coastal conditions.')
 t=honey_base(459,8)
 t.extend([(a,'Kowloon Tong')for a in ('Beacon Hill','Festival Walk Glacier','Cornwall Street Park','Shang Sin Chun Tong','Festival Walk')])
 honey(459,'F'*8+'EESSR',t,take='Kowloon Tong eating, hiking, ice skating, open space, temple and mall')
 honey(464,'F'*9+'ESRER',honey_base(464,15)[1:],take='Kai Tak restaurants, sports and shopping. Hotel omitted.',note='Confirm event dates, bookings and which mall phases are open.')
neig()
omit('468 472 477','Other articles offer similar coverage for Causeway Bay, museums and shopping malls.')


def kiosk(n,t,names,r):
 raw=huold(n,max(r))
 pairs=[raw[k-1] for k in r]
 if names:
  names=names.split('|')
  assert len(names)==len(pairs)
  pairs=[(nm,p[1])for nm,p in zip(names,pairs)]
 return pairs
honey(480,'S',huold(480,5)+[('Hong Kong Park Children’s Playground','Hong Kong Park, 19 Cotton Tree Drive, Central')],take='Six outdoor family playgrounds and green spaces')
honey(488,'F F F F F S S R A E S S',huold(488,12),note='Includes the steep Twin Peaks hike as well as the waterfront.')
honey(490,'S S A A E R S E','The Warehouse Teenage Club|Tin Hau Temple|Aberdeen Promenade|Aberdeen Wholesale Fish Market|Red Doors Studio|Horizon Plaza|Aberdeen Country Park|Ocean Park',loc=['116 Aberdeen Main Road, Aberdeen','182 Aberdeen Main Road, Aberdeen','Aberdeen','102 Shek Pai Wan Road, Aberdeen','Flat A, 21/F, Lee Fund Centre, 31 Wong Chuk Hang Road, Wong Chuk Hang','2 Lee Wing Street, Ap Lei Chau','Aberdeen','180 Wong Chuk Hang Road, Aberdeen'],take='Year-round locations around Aberdeen. Seasonal race omitted.',note='Check access to the youth centre, wholesale operations and booked studio sessions.')
honey(494,'A S F F F F F F',kiosk(494,'','',[1,2,4,5,6,7,8,9]),take='Tai O market, temple and village food. No hotel or unspecific boat operator.')
honey(495,'S S E E S S'+'F'*9,[('Yuk Hui Temple','Cheung Chau'),('Tung Wan Beach','Cheung Chau'),('Cheung Chau Family Trail','Cheung Chau')]+kiosk(495,'','',list(range(3,15))),take='Named island walks, family outings, market stalls, snacks and meals',note='Check day-use arrangements and cave access.')
honey(496,'R',kiosk(496,'','',[2,3,4,5,7,8,10,11,12]),take='Cheongsam and qipao boutiques and tailors with individual shop addresses. Online listings omitted.',note='Check location, opening and lead time. Some pieces are made to order.')
honey(497,'F'*9+'SSSR',kiosk(497,'','',[2,3,5,7,9,13,15,17,19,22,23,25,27]),take='Selected Tai Hang meals, drinks, heritage and design shops',note='Check booking and guided access at Haw Par Mansion.')
omit('482','Most entries are other eating options within one compound. Limited additional cultural addresses.')
omit('484 486','PMQ tenancy conflicts across older sources and a number of online or unlocated shops.')
omit('492','Shek O restaurants with conflicting addresses. Alternative article preferred.')
omit('493','Other market features cover most of this selection.')

def kln():
 a=re.findall('地址： (.{1,34}?) 交通',string(article(437)))
 assert len(a)==15
 G(437,'E E S A S S S E S F S E S','恐龍公園 Dino Park|史諾比開心世界|NTP Sky Garden 空中花園|城門河畔|沙田公園|香港文化博物館|車公廟|車公廟體育館|龍華酒店紅燈籠小路|陳根記|道風山|望夫石紅梅谷自然教育徑|彭福公園',lang='zh-Hant',changed='2026-08-01',title=h1(437),loc=a[:10]+a[11:13]+[a[-1]],take='Sha Tin sights, play areas, sports and relocated local dining. Includes public lantern walk, excludes a stay and a footbridge photo spot.',note='Check race days and park access. The article relocates 陳根記 to Shek Mun.')
 a=re.findall('地址： (.{1,34}?) 交通',string(article(446)))
 assert len(a)==19
 G(446,'A S S S E E E E A S R A','蝴蝶灣公園及泳灘|龍鼓灘|青山禪院|屯門公園共融遊樂場|兆禧運動場|空中滑輪運動場|屯門游泳池|清山塾|非凡！屯門河公共藝術|藍地壁畫牆|屯門市廣場|龍門居食街',lang='zh-Hant',changed='2026-07-31',title=h1(446),loc=[a[k-1]for k in (4,5,9,10,11,13,14,15,16,17,18,19)],take='Selected Tuen Mun beaches, sports, heritage, street art, shops and food area',note='The guide puts the pool at its new Lung Mun Road location. Confirm public access and bookings.')
 a=re.findall('地址： (.{1,44}?) 交通',string(article(424)))
 G(424,'A S S S S A F F','大澳棚屋區|虎山觀景台|大涌橋|新基大橋|楊侯古廟|大澳海濱長廊|大澳餅店|張財記蝦豬餅',lang='zh-Hant',changed='2026-09-07',title=h1(424),loc=[a[0]]+a[2:7]+['大澳','大澳'],take='Tai O shoreline, historic sites, viewpoint and two named snack stops. Hotel and ticket options omitted.')
kln()
G(438,'S','Zero Carbon Park|Green 18|One Taikoo Place|Siu Sai Wan Complex|The Henderson',date='2022-11-17',changed='2022-11-18',loc={2:'Hong Kong Science Park'},take='Green building study, excluding residential space',note='Architecture viewed from public areas. Some projects were still in development when written.')
G(447,'S S S S S S','Innovation Tower|M+|Hong Kong Design Institute|Run Run Shaw Creative Media Centre|K11 Musea|Asia Society Hong Kong Center',date='2022-10-28',changed='2022-11-02',loc={1:'Hong Kong Polytechnic University',4:'Kowloon Tong'},take='Contemporary architecture, omitting hotel and residential entries',note='View from public areas. Campus restrictions may apply.')
G(417,'A R R A A R','Cat Street|BeCandle|Goods of Desire (G.O.D.)|Chop Alley|Des Voeux Road West|Yuet Tung China Works',loc={1:'Upper Lascar Row',4:'Man Wa Lane',6:'Kowloon Bay Industrial Centre'},take='Antiques, local crafts, design, stamps, dried seafood and painted porcelain. Generic convenience stores omitted.',note='Older shop leads. Check current outlets, especially factory or studio visits.')
G(451,'S A E R S S F A F','Yau Ma Tei Theatre|Gwo Laan (果欄)|Broadway Cinematheque|Kubrick|Yau Ma Tei Police Station|Tin Hau Temple|Mido Cafe|Temple Street Night Market|Manakamana Restaurant',loc={2:'Yau Ma Tei Wholesale Fruit Market',3:'Yau Ma Tei',4:'Yau Ma Tei',6:'Temple Street',7:'Opposite Tin Hau Temple, Yau Ma Tei',9:'Temple Street area'},take='Yau Ma Tei heritage, independent film, market and food stops. Older dessert chain omitted.',note='Check theatre and market schedules. The police station is a heritage exterior only.')
G(467,'R R A A A A A','Golden Computer Arcade|Dragon Centre|Yu Chau Street|Fuk Wing Street|Apliu Street|Cheung Sha Wan Road|Fuk Wa Street',loc={1:'Sham Shui Po',2:'37K Yen Chow Street, Sham Shui Po',3:'DIY supplies, Sham Shui Po',4:'Toys, Sham Shui Po',5:'Electronics, Sham Shui Po',6:'Clothing, Sham Shui Po',7:'Street food, Sham Shui Po'},take='Electronics, sewing supplies, toys and specialist streets retained from an older article, omitting dated food firms.')
omit('401 430 442 471','Substantial overlap with other walks, or old lists of rapidly changing tenants.')


def hk_walks():
 M(389,'S',cc(505,'//h2'),parts=(505,),title='HKU Heritage Sights and Sites',take='Introductory guide and building-by-building audio tour, treated as one work',note='Observe campus access rules and booking requirements. Some sites can be appreciated only from the outside.')
 for n,page,route,district,types in [(408,510,'Ping Shan Heritage Trail','Ping Shan','S S S S S S S S S S A S S S'),(422,514,'Lung Yeuk Tau Heritage Trail','Lung Yeuk Tau, Fanling','A A S A A A S S A A S S S S')]:
  stops=re.split(r' \d+ ',string(article(page)).split(' Back ')[0])[1:]
  assert len(stops)==14
  G(n,'E'+types,[route]+stops,parts=(page,),title=route,loc=[district]*15,take='Heritage walk with the fourteen stops on its linked route map. Counted as a single publication.',note='Several historic structures are not open to the public. Respect local village residents and verify admission before visiting.')
 G(435,'E','The Central Route|The Sheung Wan Route|The Western District and the Peak Route',parts=(517,520,523),title='Central and Western Heritage Trail',take='Three regional walks counted together with their common introduction',note='The route texts include sites of demolished buildings. Follow the current visitor map before setting out.')
hk_walks()
G(499,'A S','烏蛟騰村|九擔租楓香林',loc=['大埔','九擔租村，烏蛟騰'],lang='zh-Hant',date='2026-12-24',by='Ellen Chan',title=h1(499),tier='Reference',take='Single seasonal family walk',note='The article reports colour in December and January. Check foliage and bus service, particularly weekday availability.')
honey(506,'F',kiosk(506,'','',[1,2,3,4]+list(range(6,16))),take='Fourteen addressed nightlife entries counted once. Closed venues omitted.',note='2023 article. Check that venues are open at the same address, along with current entry rules.')
def studios():
 pairs=kiosk(511,'','',[3,4,6,7,8,9,11,13,14,16,18,19,21,22,24])
 pairs[4]=('Hong Kong Academy of Flower Arrangement','10/F, On Hong Commercial Building, 145 Hennessy Road, Wan Chai')
 honey(511,'E',pairs,take='Selected bookable activities including calligraphy, ceramics, language, weaving, tea, shoe making, lanterns and baking',note='Older article. Check class duration, dates, teaching language and current studio before booking.')
studios()
honey(515,'R',kiosk(515,'','',[1,2,5,7,8,9,10,11]),take='Vintage shops with street addresses. Excludes Vintage 1961, listed as online-only in another source.',note='Verify current shop units. Some vintage shops relocate frequently.')
honey(518,'A S F S','Sam Ka Tsuen|Tin Hau Temple|Sankason Suisan|Lei Yue Mun Quarry',loc=['Seafood bazaar, Lei Yue Mun','Ma Wan Tsuen, Lei Yue Mun','East Wing, Sam Ka Tsuen Ferry Pier, Shung Shun Street, Lei Yue Mun','Beyond Tin Hau Temple, Lei Yue Mun'],take='Fishing village food, temple and quarry from public paths',note='Verify current access and use only public paths. Do not enter unstable or restricted areas.')
honey(521,'F',kiosk(521,'','',[2,3,5,6]),alt={3:'Good Spring Company 春回堂藥行',4:'Kung Lee Sugarcane Juice 公利真料竹蔗水'},take='Named herbal tea and cane juice shops with individual addresses',note='Food and drink discovery only. No health recommendation.')
G(513,'S S A A A S E A A A A A A A E S A A A','Statue Square|Court of Final Appeal|Des Voeux Road Central|Wellington Street|Hollywood Road|Man Mo Temple|Central–Mid-Levels Escalators|Elgin Street|Staunton Street|Queen’s Road East|Tai Yuen Street|Cross Street Market|Sham Shui Po|Tai Nan Street|Ping Shan Heritage Trail|Tsui Sing Lau Pagoda|Lamma Island|Yung Shue Wan|Sok Kwu Wan',loc={2:'Former Legislative Council Building',6:'Sheung Wan',12:'Wan Chai',14:'Sham Shui Po'},take='Six themed walks from Central to Lamma. Street names identify routes.',by='Sudhiksha',note='The tourism board is credited for several images. Verify transit between the separate walks.')
omit('503 508','Same author, related series tagged with the tourism board. Additional commercial involvement unclear.')
omit('509','Old venue list still promotes the floating Jumbo restaurant.')
omit('504','General shopping and package page. Better local alternatives.')
omit('502 507 512 516 519 522','Only navigation shell was available.')
def seafront():
 a=re.findall('地址：(.{1,38}?)(?= 交通| 開放| 營業| 石澳| 聯絡)',' '.join(cc(479,ulpath)))
 assert len(a)==14
 ulg(479,'S S S S S S S S A S S S S','紅磡都市公園|啟德海濱花園|將軍澳海濱公園|灣仔海濱公園|北角海濱花園|炮台山東岸公園|茶果嶺海濱公園|觀塘海濱花園|西九龍海濱長廊|大埔海濱公園|長沙灣海濱花園|香港仔海濱公園|荃灣海濱公園',loc=a[:2]+a[3:],take='Thirteen named public waterfronts and entry locations')
 ulg(481,'S S S E A S E A E S E F F F R','藝里坊壁畫街|舊精神病院立面|西環鐘聲泳棚|Sooper Yoo|卑路乍灣海濱長廊公園|中山紀念公園|沙灣徑|堅尼地城海旁|高先電影院|香港大學美術博物館|摩星嶺|％ Arabica|和光咖啡屋|帽子珈琲|卓越食品餅店',loc={9:'北街海怡花園3座',10:'香港薄扶林般咸道90號',12:'堅尼地城爹核士街1號裕福大廈地下G04號舖',13:'西環忠正街8號藝里坊一號地下2及2A號舖',14:'西環德輔道西294號寶立閣地下',15:'香港西營盤皇后大道西305號地下'},take='Western District arts, green spaces, cinema, coffee and local bakery',note='Verify university access and sea conditions. The swimming shed is a viewpoint only.')
 ulg(485,'S S A A A S S S S F F','萬宜水庫|西貢碼頭|萬年街|鹽田梓|橋咀島|浪茄灣|三星灣|海下灣|海下遊客中心|NN Coffee|Neko熊穴',loc={10:ula(485)[2],11:ula(485)[3]},take='Sai Kung shore visits, village, islands and two cafés. Hotel omitted.',note='Check marine park rules, sailing dates and access.')
 ulg(487,'S A S S S S E F F F','石澳巴士站|石澳村|石澳健康院|石澳情人橋|石澳泳灘|大頭洲|龍脊|可樂士多|Daphne|Sai Jai Thai Store',loc=['香港石澳石澳道','香港島石澳村','石澳新村','石澳後灘','香港島石澳','石澳後灘處','石澳','石澳大浪灣村沙灘','石澳石澳村330號地舖','石澳村784號地下B號舖'],take='Shek O seafront, village walk, hike and food',note='Use public paths for architecture views. Check tide and weather for coastal walks.')
seafront()
omit('470 483 489','Similar routes and activity lists are already represented.')
omit('473 476','Single routes rather than lists. Coastal safety and permissions need current information.')


whguide(465,edits={6:('蘇廬','大澳吉慶街86-88號地下')},r='1-8',take='Eight Tai O stops with street addresses, including the Chinese names for two English café and snack listings in G494',note=wkold)
omit('273 384 405 420 433 444 453','General or dated material. More useful specialist alternatives already represented.')
omit('353-356 358 360 362-363 365 368-369 371-373 376-377 379-380 382 385 387-388 390 392 395 397 403 406 466 498 500','Publisher landing, subject or directory page, or practical information without a suitable selection.')
omit('396 412 425','Template neighbourhood entries superseded by more detailed local guides.')
omit('411','Ticket and discount emphasis. Lantau stops considered elsewhere.')
omit('501','Seafood dishes and practical tips rather than specific establishments.')

