omit("229 230 233 235-237 242 246 247 251 253 267 273 275 278 279 286 322 330 331 334 337 340 343 346","Publication landing, archive or series page")
omit("260 268 276 283 290 297 304 311","Relocation introductions and directories with geographic errors, including Guangzhou sights in Shenzhen")
omit("280 294 301 315 321","Single retail or heritage profile, with limited distinct recommendations")
omit("317","Awards recap, no independent restaurant selection")
omit("271","Short sports infrastructure news and photos")
G(264,'SSSS','Dapeng Fortress|Dapeng South Gate|Residence of General Liu Qilong|Tianhou Palace',alt={1:'Dapeng Fortress 大鹏所城',2:'Dapeng South Gate 大鹏所城南门',3:'Residence of General Liu Qilong 将军第'},loc=['Pengcheng Village, Dapeng','Dapeng Fortress','South Gate Street','Pengcheng Street'],take='Walled city and three specific landmarks',changed='2019-01-18',by='Rodney',note='Verify temple identity. The supplied Chinese gloss is doubtful.')
G(272,'ASSSSS','Nantou Ancient City|Nancheng gate|Dongcheng gate|Guandi Temple|Dongguan Hall|Nantou Ancient City Museum',alt={1:'Nantou Ancient City 新安古城',2:'Nancheng gate 南头古城垣南门',3:'Dongcheng gate 南头古城垣正门',4:'Guandi Temple 关帝庙',5:'Dongguan Hall 东莞会馆',6:'Nantou Ancient City Museum 南头古城博物馆'},loc={6:'Outside South Gate'},changed='2019-01-19',by='Rodney',tier='Reference',note='Short background sketch preceding more recent development.')
G(287,'SSSS','Yantian Waterfront Plank Road|Guta Park|Dameisha|Xiaomeisha',loc={2:'Zhongying Street end'},changed='2019-01-16',by='Rodney',tier='Reference',note='Coastal route description only. Check for disconnected stretches and current beach access.')
G(308,'RRRRRRRRR A RRR','Luohu Commercial City|Hang Chen Arts Plaza|Carrianna Friendship Square|Metropop Mall|Friendship City Moaye|Diamond Plaza|King Glory Plaza|International Trade Center|Rainbow Department store|Dongmen Market|KK Mall|MixC|Shuibei Jewellery Park',loc=['Luohu station','Outside exit E2','Renmin Nan Lu','Renmin Nan Lu','Connected to Metropop','Second-floor footbridge','Luohu','Luohu','International Trade Center','Laojie','Grand Theater','Luohu','Shuibei'],alt={3:'Carrianna Friendship Square 佳宁娜购物广场',5:'Friendship City Maoye'},changed='2018-07-20',by='Rodney',take='Core shopping walk and market alternatives, omitting incidental references to restaurants',note='Dated walk between named shopping centres. Verify tenant and walkway changes.')
G(323,'F','RichKat|RichKat|TAPS|ET Brewery|Craft Head|Half Ton & Friends (Chegongmiao)|Half Ton & Friends (OCT)|HalfTon & Friends (BrewTown)|HalfTon & Friends (Heping Laowu)',loc=['福华一路3号领展中心城L1层RL1017','民田路138号城建购物公园北园148','民田路64号星河 Coco Park二期西门','南山区海德三道60号','福田区新洲中心村78栋二楼','福田区泰然四路泰然工业园212栋106','南山区沙河街道华侨城东部工业区A2栋1层','宝安区新安街道兴东社区创业二路啤酒小镇E3栋EL140','龙岗区坂田街道岗头社区禾坪岗禾坪老屋4号4-2'],alt={1:'RichKat 猫员外啤酒馆',2:'RichKat 猫员外啤酒精酿馆'},date='2026-03-03',by='Bao Ge',take='Five brewpub brands and nine identified locations',note='Check the final branch address. English and Chinese formatting differ.')
def eye(n,types,names,**kw):
 # Use only displayed source credit. The date embedded in a URL may mark a later update.
 G(n,types,names,**kw)
eye(263,'E','Shenzhen Sports Center|Universiade Center|Futian Sports Park|Shenzhen Bay Sports Center|Luohu Sports Center|Mission Hills Golf Club',by='Shenzhen Municipal Talent Affairs Bureau',note='Public fitness venue overview. Check public hours and reservations. Mission Hills spans Shenzhen and Dongguan, use the Shenzhen clubhouse only.')
eye(293,'E AR AAS E ER A E S E A SSSS','Blue Coast Line|OCT Harbour|K11 ECOAST|Shenzhen Bay|Sea World|Shenzhen Bay Culture Square|Bay Area Charm Line|Window of the World|MixC World|Nantou Ancient Town|Bay Glory Ferris wheel|Guiwan Park|Shenzhen Cross-city Line|Shennan Boulevard|Guomao Building|Diwang Building|Civic Center|Lianhua Hill Park',loc={1:'Shenzhen Bus Group, OCT Harbour loop',3:'Shekou',5:'Shekou',7:'Shenzhen Bus Group, Window of the World to OH Bay',11:'OH Bay',13:'Shenzhen Bus Group, Window of the World loop'},alt={1:'Blue Coast Line 蔚蓝海岸线',7:'Bay Area Charm Line 魅力湾区线',13:'Shenzhen Cross-city Line 城市纵贯线'},add='OH Bay|Splendid China',addtypes='AE',take='Three sightseeing bus routes and selected landmarks',note='Some are pass-by landmarks. Check stops before planning to get off.')
eye(300,'S','Pingshan River|Chi’ao Bridge|Shenzhen Natural History Museum|Pingshan River Wetland Park|Shenzhen Technology University',by='Shenzhen Daily',loc={1:'Pingshan riverbank cycling path'},note='River cycling guide. Check museum opening, campus access and cycle hire individually.')
eye(307,'S S SS S S R','Shenzhen Central Park|Bijia Hill Sports Park|Sunny Lawn|Banyan Square|Blue Magpie Home|Bijia Hill Park|UpperHills',loc={3:'Central Park',4:'Central Park',5:'Central Park'},note='Linked park walk. Distinguish Bijia Hill Park and the sports park.')
eye(314,'SSSSR A','Xinzhou Mangrove Greenway|Fuqi Amusement Park|Mingyue Sports Park|Zhongfu Study|XIA Space Phase II|Jinhua Road',by='Shenzhen Daily',loc={4:'Shixia',5:'Next to Shixia Times Plaza',6:'Demonstration section'},note='Children’s library is age restricted. The planned BOX project is excluded.')
eye(320,'A SSSS A','Shangwei Art Village|Zhangkengjing Park|Zhangkengjing Country Trail|Zhangkeng campsite|Provincial Greenway No. 5|Gankeng Ancient Town',by='Shenzhen Daily',loc={4:'Zhangkengjing Country Trail',5:'Approach to Gankeng'},note='Longhua walk includes unpaved forest trail sections.')
eye(326,'S','Shenzhen Bay Park|Neilingding Futian National Nature Reserve|Futian Mangrove Ecological Park|OCT Wetland Park',by='Shenzhen Daily',note='Separate sites. The reserve and OCT wetland require advance reservations. Check open gates and migratory-season quotas.')
omit("265 288 295 302 309 316","Tagged rewards campaign with banking promotion")
omit("281 313","Bank or card offers embedded in trip copy")
def hn_body(n):return string(article(n).xpath('//article')[0])
def hn_addr(n):
 return re.findall(r'地址[：:]\s*([^ ]+)',hn_body(n))
def hn_titles(n,prefix=''):
 return [re.split('[｜]|——|──',string(e).split('】')[-1])[0].strip()for e in article(n).xpath('//article//h2|//article//h3')if re.search(prefix,string(e))]
def synd(n,types,names,**kw):
 hk(n,types,names,kind='Syndicated local editorial',**kw)
p262=hn_addr(262)
p262[5]='深圳市福田福華一路卓悅one avenue商場東區B1層'
p262[10]='深圳市福田星河COCO Park 1樓L1098B號舖'
hk(262,'F'*14+'RRRR',hn_titles(262)[:14]+['深圳山姆會員商店']*4,loc=p262,take='Fifteen numbered sections in the body, with four Sam’s Club branches separated',note='Headline and body totals differ. Membership and limits on carrying meat across the border matter. Confirm branches before visiting.')
hk(270,'FAFF','紀錄餘生車輪餅|潮汕小食街|茉莉奶白|想你的夜·小羅臭豆腐',loc=['深圳市羅湖區永新街51-6號','東門人民路一街13號寶華樓購物中心地下','深圳市羅湖區東門太陽百貨1樓','深圳文和友老街蠔市場L1層'],take='Six tasted foods, grouped into their four named stops',note='Three dishes share a food street with no stall names. Mixed verdict on the stinky tofu. Check 2023 shop locations.')
synd(285,'SSSA','鳳凰山森林公園|鳳岩古廟|人才林公園|鳳凰古村',loc=['深圳市寶安區福永街道鳳凰村','鳳凰山','寶安區鳳凰山森林公園內','寶安區鳳凰山大道172號'],note='Shenzhen Pai feature. Check stream conditions before taking the waterside path.')
synd(292,'SSSSSSS','馬巒山|獅子岩|梅亭|梅花林|羅氏大屋|馬巒瀑布|翠微徑',alt={5:'羅氏大屋 庚子首義舊址'},take='Named highlights from the first-person trail account',note='The 2026 reprint describes a December 2023 hike. Mixed verdict on the waterfall. Allow for distance and check trail conditions.')
synd(299,'S','環深圳水庫綠道二期|東湖公園西門|湖光塔|連翠橋觀景長廊|翠湖文體公園|淘金山綠道|梧桐綠道',note='The new section links two longer routes. Check cycle restrictions on each section.')
synd(306,'S','環西麗湖綠道|山海連城延長線|梧桐綠道|山海連城沿海綠道|銀湖山郊野公園|華僑城綠道|福田河綠道|鹽梅路綠道|淘金山綠道|大沙河生態長廊|深圳灣綠道',loc={1:'西麗湖問山疊水驛',2:'前海段',3:'羅湖區',4:'前海灣段',5:'靠羅湖未來學校一側登山口'},take='All eleven numbered routes',note='Check cycling restrictions. Two paths have weekend and holiday bans, and several routes limit bike-share access.')
hk(319,'ASRRAASRRA',hn_titles(319,'深圳灣口岸鄰近好去處【'),loc=[hn_addr(319)[0],'']+hn_addr(319)[2:6]+['前海']+hn_addr(319)[6:],tier='Reference',take='Ten profiled visits. Most are repeated in the longer free sights list. The food recommendations link elsewhere.',note='The north library is incorrectly assigned the same address as the OH Bay bookshop. Its address is withheld. Some trips beyond Shenzhen Bay require travel.')
synd(325,'SSSA','深圳灣綠道|前海石廣場|海上世界文化藝術中心|歡樂港灣',loc=['南山區']*3+['寶安區'],note='ShenzhenWeekly coastal outing tips. Verify cycle access, especially at OH Bay.')
p336=hn_addr(336)
p336[0]=''
p336[8]='大梅沙'
p336[9]='深圳福田區中洲灣C Future City負2樓'
hk(336,'SS RRRRRR SR',hn_titles(336,'深圳書店【'),loc=p336,alt={6:'深圳溪木質素年 溪木素年良伴書屋'},note='Two library addresses appear copied from other stores in the same article and are omitted. Check the Shekou bookshop spelling and book library tours in advance.')
hk(339,'R','樂沙兒 LESHAER|酷樂潮玩|SRAM Experience Center|挪客Naturehike|wildNOW|超級黑膠工廠|山姆會員商店（前海店）|壹方匯',loc=hn_addr(339),take='Centre, six profiled shops and nearby Sam’s Club',note='Two camping stores share one heading. Check membership requirements for Sam’s.')
hk(345,'SRERRSRF','人才公園|海岸城|保利劇院|深圳灣萬象城|天虹商場（后海店）|深圳大學|雲城萬科里|simple hut簡屋咖啡',loc=hn_addr(345),note='Line 13 station excursions. Verify the show calendar and university visitor registration.')
p329=hn_addr(329)
a329=dict(zip([1,2,3,4,5,6,10,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,30],p329))
del a329[5]
hk(329,'AARRSA SASSAAS SRSESS ASASSSS ARSR',[s.split('—')[0]for s in hn_titles(329)[:30]],loc=a329,take='First thirty individually profiled sites. Excludes linked roundups and promotional bookings.',note='The north library repeats a shop address, omitted here. Free entry may require booking and does not cover paid facilities.')
hk(333,'E'*8+'S'+'E'*4+'S','深圳錕鵬卡丁車運動中心|極速飛車賽車俱樂部|龍崗ONE KART一個卡丁車|觀瀾湖運動公社漂卡E族賽車|世界之窗阿爾卑斯冰雪世界|卡魯冰雪世界|深圳東部冰雪創新城|海昌·樂漫冰雪王國（深圳海雅店）|深圳觀瀾海洋世界|歡樂港灣「灣區之光」摩天輪|深圳Nerd.Cave抱石館|湯崎．湯泉生活TENZ|錦綉中華民俗村|深圳野生動物園',loc=hn_addr(333),take='Fourteen individually profiled stops. Excludes linked water park list and booking offers.',note='Has booking links. Check vehicle and snow activity height, age and equipment requirements.')
a342=hn_addr(342)[8:]
a342[0]='南山海雅繽紛廣場，南海大道2746號'
a342[2]='平安金融中心'
a342.insert(8,'寶安')
hk(342,'RRRRRR ARRRRR AF',hn_titles(342)[9:23],loc=a342,take='Sections 10–23. Excludes nine forward-looking entries with estimated opening dates.',note='Confirm openings and tenants. The printed PA Mall address appears copied from Prince Bay. Its alternative location comes from the description.')
omit("348 350 352 354 356 358 360 362 364 365 367-371","Category folders for walks, shopping, sights and food")
eye(366,'ARRRRRRRRR','Huaqiangbei|SEG Electronics World|SEG Communications Market|Xiandaizhichuang Building|Longsheng Accessories City|Huitong Communication Building|Mingtong Cosmetics Building|Yuanwang Digital Mall|AI Robot Life Pavilion|Feiyang Times Building',by='Shenzhen Daily',loc={9:'2/F, Yuanwang Digital Mall'},alt={1:'Huaqiangbei 华强北',2:'SEG Electronics World 赛格电子市场',3:'SEG Communications Market 赛格通信市场',4:'Xiandaizhichuang Building 现代之窗大厦',5:'Longsheng Accessories City 龙胜配件城',6:'Huitong Communication Building 汇通通信大厦',7:'Mingtong Cosmetics Building 明通化妆品大厦',8:'Yuanwang Digital Mall 远望数码商城',10:'Feiyang Times Building 飞扬时代大厦'},note='Specialist markets, including the AI showroom. Compare prices, activation, warranty and refurbished status before purchase.')
def u_food_cards(n,*,change=None,**kw):
 names=[re.split(r'｜\d+\. ',t)[-1].split(' - ')[0]for t in uh(n)if re.search(r'｜\d+\. ',t)]
 loc=ua(n)
 for i,a in (change or {}).items():loc[i-1]=a
 assert len(names)==len(loc),(n,names,loc)
 hk(n,'F',names,loc=loc,**kw)
u_food_cards(261,take='All ten Guomao station profiles')
hk(269,'E','斑斑馬道館|蟲電寶道館|小磁怪道館',loc=['深圳市福田區福華一路3號領展中心城 G層 RG074號','深圳市龍華區人民路4022號壹方天地 A區 L1層','深圳市寶安區前海壹方城 B2層搗谷島谷街區'],alt={1:'Pokémon官方卡牌道館 深圳福田 斑斑馬道館',2:'Pokémon官方卡牌道館 深圳龍華 蟲電寶道館',3:'Pokémon官方卡牌道館 深圳寶安 小磁怪道館'},note='Trading-card play and specialty merchandise. Check tournament and casual play schedules.')
un277=['香港中文大學（深圳）','深圳北理莫斯科大學','中山大學（深圳校區）','深圳大學粵海校區','深圳大學麗湖校區','南方科技大學']
a277=[s+' '+a for s,a in zip(un277,ua(277))]
hk(277,'F','驪軒茶餐廳|海月廷餐廳|逸帆風順餐廳|香波餐廳|湖濱餐廳|一食堂|二食堂|東園食堂|西園食堂|聽山餐廳|伐木餐廳|中心餐廳|荔園餐廳',loc=[a277[0]]*4+[a277[1]]*3+[a277[2]]*2+a277[3:5]+[a277[5]]*2,take='Thirteen named dining halls at five universities across six campuses',note='Visitor registration, ID, academic calendars and permitted days matter. A surcharge for Shenzhen University visitors is reported.')
hk(284,'R','山姆超市|沃爾瑪|盒馬鮮生|Costco開市客|麥德龍|超會買倉存折扣超市|永輝百佳|挺惠買折扣艙|掃貨貓|Ole’精品超市|元初超市|美宜多超市|人人樂超市|RT-MART大潤發|華潤萬家',loc=['前海，深圳南山區怡海大道5246號','深圳紅嶺店，福田區八卦二路一號旭飛花園B棟1-2層','景田店，景田南路30號歲寶百貨一至二樓','深圳市龍華區民達路68號','深圳羅湖商場，寶安北路4008號2號樓首層','寶安區藝展四路6號藝術小鎮中區2號樓滿京華滿紛天地B1','羅湖區東門街道東門中路2118','大浪商業中心店，深圳龍華區大浪街道橫朗社區同富裕工業園區第5棟第2層','龍華區壹方天地D區B1層B1-012商店','南山區海德三路與科苑大道交匯處深圳灣萬象城B1','深圳市福田區蓮花支路1004號','羅湖區桂園路88號一樓','南山區赤灣四路36號海景大廈1樓105號舖','龍華街道辦和平東路與東環二路交界西南角','龍華街道人民路美麗AAA大廈'],take='Fifteen editorial profiles. One branch from each directory for identification.',note='Confirm recent branch changes and membership requirements. Cross-border food rules apply.')
u_food_cards(328,change={10:'深圳南山區粵海街道岸社區中心路3019君尚L5層502號舖'},take='Twenty profiled Nanshan eateries and cafés')
u_food_cards(332,take='All ten Gangxia station restaurants, drinks and cafés')
u_food_cards(338,take='All 25 individual café profiles across the city')
def ux(n):
 tt=utr(n)
 res=[]
 for m in re.finditer(r'地址[︰：:]\s*',tt):
  s=tt[m.end():m.end()+90]
  res.append(re.split(r' ?(?:[｜]|交通|營業|開放|平均|人均|電話|抵達|點擊|前往|預約|價錢|收費|官方|開業)[方時：:︰法間及日網站]?| \+',s)[0].strip())
 return res
hk(291,'F',[s for s in uh(291)[9:]if '地址' not in s and '推薦' not in s],loc=ux(291),tier='Reference',take='Twenty hotpot restaurants arranged by district',note='The same publication reuses substantial hotpot coverage across its district guides, sometimes with spelling changes.')
hk(298,'F','蘩樓（羅湖口岸佳寧娜廣場店）|蘩樓（華強北總店）|利寶閣（嘉里建設廣場店）|唐宮・粵菜海鮮（東門店）|陶陶居・臻品（金光華店）|陶陶居（卓悅中心店）|新芳都酒樓（羅湖店）|春滿園（時代店）|悅景酒家（羅湖店）|悅景酒家（福田店）',loc=ux(298),take='Seven dim sum profiles with ten branches given',note='The Times Square Chunmanyuan branch differs from the one reported closed elsewhere.')
b305=[s.split('｜')[-1]for s in uh(305)if '｜'in s and '推薦｜' not in s]
b305[21:22]=['深圳鹽田海鮮街','師公會海鮮酒家','三號碼頭．海鮮飯店']
a305=ux(305)
a305[23]=a305[23].split(' *')[0]
a305[36]='光明區 '+a305[36]
a305[-1]='坪山區 '+a305[-1]
a305[21:22]=[a305[21]]*3
hk(305,'F'*21+'A'+'F'*23,b305,loc=a305,tier='Reference',take='All 43 district profiles including two establishments named within the Yantian seafood street entry',note='Restaurant locations on the seafood street are approximate. Much of this collection is also in U Travel district guides and its general food digest, counted together only in the district guides.')
b312=[re.sub(r'^\d+\.\s*','',s.split('｜')[-1])for s in uh(312)if '｜'in s]
a312=ux(312)
rr312=[int(i)-1 for i in ids('1-5 7 8 32-35 37-52 55 57 58 60')]
hk(312,'F',[(b312[i],a312[i].split(' 深圳美食深圳')[0])for i in rr312],tier='Reference',take='Selected additional tea, barbecue, international cuisine, hotpot and dessert leads',note='Much of the main digest is repeated in this publication’s specialist lists. Not counted as a separate vote.')
hk(318,'F',['三出山火鍋']*2+['馮校長老火鍋']*2+['珮姐重慶火鍋']*2+['巴奴毛肚火鍋']*3+['漁惑（羅湖國貿 Spring 店）']+['鮮潭蒸汽石鍋魚']*3+['潮德阿水（福田卓越世紀店）']+['潮發潮汕牛肉店']*3,loc=ux(318),take='Eight profiles with all seventeen Futian and Luohu branch addresses',note='No rating values recorded. Check the similarly named INTOWN and One Avenue sites.')
b324=[s.split('. ',1)[1]for s in uh(324)if s.startswith('深圳牛肉火鍋｜')]
a324=ux(324)
d324=[s.removesuffix('詳情')for s in uh(324)if s.endswith('店詳情')]
d324.insert(17,'')
assert len(a324)==len(d324)
hk(324,'F',[s for s,q in zip(b324,[4,5,6,2,1,2,4,3])for _ in range(q)],loc=[(s+' '+a).strip()for s,a in zip(d324,a324)],take='Eight beef hotpot profiles, plus the separate addresses given for each',note='Treat the branch lists as location information. Verify opening and reservation rules.')
p335=ux(335)
hk(335,'E'*6+'S'*8+'AAA','深圳玩美攻略WonderMeet|Party day運動超樂園（萬達廣場深圳龍崗店）|XONE蹦床攀岩體適能運動中心（福田保稅區店）|朗玩ROUND ONE（壹方天地店）|東門町歡樂城|魔法谷探洞公園（龍華COCO CITY店）|深圳灣公園|龍崗兒童公園|翠湖文體公園|華英路景觀公園|龍崗大嶺鼓公園|恩上濕地公園|虹橋公園|福田上步綠廊星空園|觀瀾古墟|清平古墟|紅木文化古鎮',loc=p335[11:14]+p335[15:18]+p335[60:69]+p335[70:72],tier='Reference',take='Six indoor play locations, eight parks and three market towns',note='Multi-topic digest that reuses specialist material. Proposed cultural venues, bookings, hotels and scores excluded.')
def u_numbered(n,pattern):
 return [re.split(r'[｜|]\s*\d+\.\s*',t)[-1].strip()for t in uh(n)if re.search(pattern,t) and re.search(r'[｜|]\s*\d+\.',t)]
a341=ux(341)
a341[21]=a341[21].split(' 2025')[0]
hk(341,'R'+'F'*17+'RREERR',['福田星河 COCO Park']+u_numbered(341,'^2025'),loc=a341,take='Centre and all 23 numbered tenant sections. Hotel booking boxes omitted.',note='Body labels refer to 2025. Check tenants. The centre and individual listings give different Fuhua 3rd Road numbers.')
hk(344,'F'*14+'SEERRR',u_numbered(344,'深圳卓悅中心美食')+['The Theatre劇院','奈爾寶家庭中心','CGV影城','HARMAY話梅','Olé精品超市','One Avenue卓悦中心'],loc=ux(344)[:20],take='Fourteen restaurants and cafés, five named leisure or retail visits and the shopping centre',note='The Theatre appears for its photogenic facade. Check evening opening and the nature of the venue.')
hk(347,'ASS','甘坑古鎮|狀元府|南香樓',loc=['深圳市龍崗區吉華街道甘李路18號','甘坑古鎮','甘坑古鎮'],tier='Reference',take='Two heritage exteriors in the village',note='Mainly transit and accommodation booking information. Verify entry to buildings separately.')
hk(349,'E',[k.split('｜')[1].strip()for k in uh(349)if '｜'in k],loc=ux(349),take='Eighteen leisure spa profiles across five districts',note='Check the exact service, hours, minimum spend and overnight conditions. Scores and wellness claims excluded.')
hk(351,'RRRSASAS','深圳萬象城|KK Mall 京基百納空間|福田星河COCO PARK|深圳博物館|東門步行街|洪湖公園|向西村|地王觀光．深港之窗',loc=ux(351)[:4]+['羅湖',ux(351)[4],'羅湖',ux(351)[5]],tier='Reference',take='Only the eight outings in the border transit explainer',note='Includes the museum at the Civic Center in Futian and a Futian mall, both farther afield than the headline suggests.')
hk(353,'RRRAASESR','萬象天地|前海壹方匯|深圳灣萬象城|南頭古城|南海意庫|海上世界文化藝術中心|世界之窗|關山月美術館|光明大仟里商場',loc=ux(353)[:2]+['南山','南山','蛇口','蛇口']+ux(353)[2:5],tier='Reference',take='Nine outings in the Shenzhen Bay Port transit guide, excluding accommodation',note='Several are distant from the crossing.')
hk(355,'RRRSRAESEESSSR',u_numbered(355,'^福田好去處'),loc=ux(355),note='Futian district guide. The museum’s ancient art building is distinct from the Civic Center branch.')
a357=ux(357)[:18]
a357[15]=a357[15].split(' 2026')[0]
hk(357,'F'*14+'EEER',u_numbered(357,'^2026深業上城(?:美食|玩樂)'),loc=a357,take='UpperHills food and leisure selections, omitting accommodation',note='Check opening status, especially for the branded ice cream outlet.')
hk(359,'R'*5+'EEEE S S','深圳K11 ECOAST|DAST創意零售街區|MUJI|玩具反斗城|聞獻|HOOP PARK籃球公園|Meland|星際傳奇X反斗樂園|聯娛影城|d\'strict|海上世界文化藝術中心',loc=['蛇口太子灣區南海大道太子港']+['K11 ECOAST']*9+['蛇口'],add=list(zip(terms('海底撈|LARES樂瑞西牛扒|西塔老太太泥爐烤肉|西貝莜麵村|新白鹿餐廳|蛙來啦|淘米撈·米湯脆魚火鍋|干烘·鐵板燒料理|龍蝦面館|墨脫石鍋野生菌火鍋|黔山貴水'),['K11 ECOAST 北館 L1']*3+['K11 ECOAST 北館 L2']+['K11 ECOAST 北館 L4']*2+['K11 ECOAST 南館 4樓']*2+['K11 ECOAST 南館 5樓','K11 ECOAST 南館 6樓','K11 ECOAST 南館 7樓'])),addtypes='F',take='K11 retail and entertainment table, nearby arts centre and selected distinct food tenants',note='Check availability during phased opening, especially immersive exhibits.')
a361=ua(361)
a361.insert(0,'萬象天地')
a361.insert(10,'萬象天地北區潮流實驗場L4層NL412')
hk(361,'SSR'+'F'*9+'ERR','Bubblecoat Elephant|HAUS NOWHERE|Mardi Mercredi|SeeSaw Coffee|羲和雅苑|奈雪的茶|去茶山|GreyBox Coffee|O\'eat Blossom&Pelican|慶春樸門|HULO HULO|Cycle&Cycle|MELAND CLUB|BOW LIVING|萬象天地',loc=a361,take='MixC World shopping, art, family and café profiles',note='The headline exhibition is dated. Verify current installations.')
hk(363,'SFSAFRSFAFAS',[k.split('｜')[-1].strip() for k in uh(363)if '號線景點｜' in k],loc=ux(363),take='All twelve stops in the Metro Line 2 itinerary')
