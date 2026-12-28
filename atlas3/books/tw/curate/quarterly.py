
def trh(n):return cc(n,'//strong|//b')[4:]
def traddr(n):return [x.strip('🕑 .')for x in re.findall('🚩(.{2,101}?)(?= [^\\x00-\\x7f] |[☎🔗🕝🌐📞🚇🕘💰⏰📌🕙🕒🚲]|\\s*Gallery)',fullbody(n))]
def twa(n):return [x for x in trh(n)if re.search('[\u3400-\u9fff]',x)]
def trq(n,t,names=None,loc=None,**kw):
 a=traddr(n) if loc is None else loc
 h=twa(n) if names is None else terms(names)
 assert len(a)==len(h),(n,len(a),len(h))
 key=re.findall('TEXT (.{1,39}?) PHO',fullbody(n))
 G(n,t,h,loc=a,by=kw.pop('by',key[0] if key else 'Taipei Quarterly'),title=cc(n,'//h2')[0],**kw)
def city(n,t,names,**kw):G(n,t,names,title=cc(n,'//h2')[0],**kw)
city(15,'E',cc(15,'//h3'),loc=['Taipei City sections','Dadaocheng Wharf and Taipei City bank','Taipei City bank, Jingmei','Huajiang Bridge area on the Taipei City side','Shilin'],take='Five Taipei riverside cycling corridors. No rides across the city boundary counted.',note='Check current riverside works, flood closures and access points.')
city(16,'S S S E S S S E A S S S S S A S E S S S S S S S',sel(16,'//h3','1-22 24 25'),take='Twenty-four civic highlights. Omitted the Beitou outdoor bath under closure.',note='Check G233 on Taipei 101. The Sun Yat-sen site is retained for its grounds only. Check access to Plum Garden.')
city(172,'S A A E S S S S A S S S',sel(172,'//h3','2-13'),take='Landmarks of the city’s LGBTQ+ history and rainbow crossings',note='Some places mark historical events and are viewed from public areas only. No assumption of indoor access to institutions.')
city(178,'S S A S R S S S R A S A S A S E E A S E','Taipei Grand Mosque|Taipei Cultural Mosque|Treasure Hill|Xinyi Assembly Hall|Taipei 101 Mall|Taipei Music Center|Taipei City Wall-North Gate|The Railway Department Park|Taipei City Mall|Chifeng Street|Thermal Valley|Zhuzihu|Baishihu Suspension Bridge|Songshan Cultural and Creative Park|Jimmy’s Moon Bus|Taipei Children’s Amusement Park|Maokong Gondola|Dadaocheng Wharf|Taipei Zoo|Xiangshan (Mt. Elephant) Hiking Trail',take='Mosques and selected day-route stops for Muslim visitors. Prayer rooms, lodging and the Beitou museum omitted.',note='Inclusion on the city’s itinerary is not evidence of halal certification. Check admission and prayer arrangements.')
def firstquarters():
 a=traddr(210)
 names='Bangka Lungshan Temple|Herb Lane|Guangzhou Street Night Market|Bangka Park|Bopiliao Historic Block|Dongsanshui Street Market|Xinfu Market|Wanderland Hirunomi 萬華世界下午酒場|Aikyo Soft Cream 愛嬌青春製冰室|Forty-Four Shops|Baoan Temple|Taipei Confucius Temple|Teacher’s Mansion|Dalong Market|Chongqing Soy Milk 重慶豆漿|Ju-Ren Tofu Pudding 舉人豆花|Chengmei Riverside Park|Ciyou Temple|Raohe Street|Songshan Market|Abula Little Eats 阿布拉小吃店|Yu Hua Xing Pastry Shop 御華興餅店'
 trq(210,'S A A S A A A F F A S S S A F F S S A A F R',names,loc=['Bangka, Wanhua']*7+a[:2]+['Dalongdong, Datong']*5+a[2:4]+['Xikou, Songshan']*4+a[4:],take='Three neighbourhood walks and six specific food addresses',note='Some architectural sights are exteriors. Check temple and market hours.')
 trq(213,'R',take='Four long-established shops for bamboo and wood, herbs, incense and embroidered shoes')
 trq(219,'R R E E R S',['Taipei City Mall']+twa(219)[:3]+['Mangasick',twa(219)[-1]],loc=['Taipei Main Station underground shopping area']+traddr(219),take='Animation, games, comics and independent graphic books')
 trq(222,'F F E E',twa(222)+['EZ5 LIVE HOUSE'],take='Music cafés and live listening venues',note='Check programmes, booking and admission.')
 trq(225,'F F F S E E E',twa(225)+['OBJECT TAIPEI STORE','LOST TAIWAN','VIVELAND VR'],take='Coffee, tea, art, hands-on design and games',note='Confirm activity times and age requirements.')
 trq(330,'S A S S E S S F F F F',trh(330)[:1]+trh(330)[2:9]+twa(330),loc=['Nanhai area, Zhongzheng']*7+traddr(330),take='Botanical garden, cultural institutions, theatre and neighbouring food. School omitted.')
 trq(331,'E E E E F S',trh(331),loc=['Beitou']*4+traddr(331),take='Four Beitou mountain trails and two urban stops',note='Beitou Museum is a separate institution from the Beitou Hot Spring Museum. The New Taipei reference is a view from the hike.')
 trq(340,'F',take='City hotpot including one karaoke combination, retaining the named branches')
 trq(348,'S S S S S',take='Five historic buildings and cultural spaces on a literary and design walk')
 trq(349,'S S S F F F F F',take='Wenzhou Street, historic homes, cafés and street food')
 trq(350,'E S S F E S S E','Miramar Ferris Wheel|Taipei 101|Taipei Nan Shan Plaza|Moonstar|Elephant Mountain Trails|Bishan Temple|Four Seasons Corridor Observation Deck|Battleship Rock',loc=['Miramar Entertainment Park','Xinyi','Xinyi','Beitou Incinerator','Xinyi','Neihu','Beitou','Beitou'],take='Eight evening viewpoints, including a restaurant inside the incinerator',note='Check restaurant hours, deck works at Taipei 101, trail safety and last transport.')
 trq(351,'S R R S R',[trh(351)[i]for i in (2,5,7,11,13)],take='Photography museum, specialist showrooms, library and gallery')
 trq(352,'R R F A R R R R',trh(352)[1::2],take='Chaozhou and Yongkang Street crafts, picture books, vintage clothing, antiques, food gifts and tea')
firstquarters()
trq(438,'E',[x for x in twa(438)if 'Festival'not in x],take='Climbing, skateboarding, pump track and skating venues. Festival omitted.',note='Both climbing gyms require reservations. Verify age rules, training requirements and available gear.')
trq(439,'E E E F F','Keelung Riverside Bikeway|Jingmei|Xindian Riverside Bikeways|Ruins Coffee Roasters|Whoosah',loc=['Taipei City sections','Jingmei bank, Wenshan','Taipei City bank']+traddr(439),alt={2:'Jingmei Riverside Bikeway',3:'Xindian Riverside Bikeway'},take='Taipei stretches of three cycling corridors and two café addresses. Cross-border extensions excluded.')
trq(440,'R R R',trh(440)[1::2],take='Three specialist bicycle shops with cafés')
trq(442,'S S F A F A E','Zhishan Cultural and Ecological Garden|Zhishanyan Huiji Temple|Shan Wu·Zhishan 山屋．芝山|Shidong Market 士東市場|No. 137 Rice Noodle Soup|Tianmu Life Market 天母生活市集|Shuangxi Riverside Bikeway',loc=['Zhishanyan, Shilin']*2+traddr(442)[:2]+['Stall 137, Shidong Market']+traddr(442)[2:]+['Tianmu, Shilin'],take='Tianmu history, food market, café and riverside leisure')
trq(446,'S R F F F R R R R F F',[s for s in trh(446)if len(s)>3],take='Museum, independent bookshop, two department-store pastry counters, eyewear, vintage, meals and drinks')
trq(447,'S S S S S S S S',twa(447)[:3]+['Museum of Drinking Water','Guanyinshan Reservoir']+twa(447)[3:],loc=traddr(447)[:3]+['Taipei Water Park','Gongguan, scheduled visits only']+traddr(447)[3:],take='Rail, water and postal history, preserving the two water heritage stops within the larger outing',note='Verify museum hours and guided access to the reservoir. The Gongguan site is in Taipei City.')
omit('216','Product feature. Only one adequately located gift shop.')
omit('228 339 347 448','One or two featured locations. Did not split the sites further to count them as lists.')
omit('17','General food and drink guide overlapping many district articles.')
omit('166 183 188','Navigation shell only in available response.')


def qzh(n,k,t,names,**kw):
 zh(n,t,names,by=k,title=cc(n,'//h2')[0].lstrip('｜'),**kw)
qzh(317,'Wei Lin','S','郵政博物館台北館|台北火聖廟|台北永靜廟',tier='Reference',take='Three stamp collecting destinations in a short illustrated feature',note='Confirm the availability of souvenir stamps and observe temple etiquette.')
qzh(328,'Eric','S E S S','地熱谷|瀧乃湯|天狗庵史蹟公園|北投公園',take='Historic Beitou spring district, omitting the museum under repair and historical inns no longer standing',note='The article predates the closure reported in G233.')
qzh(413,'蔡舒湉','A F F S A R A F F','太平市場|阿角紅燒肉劉美麗|珠記大橋頭油飯|大稻埕慈聖宮|迪化街|李日勝|永樂市場|林合發油飯|丸隆生魚行',loc=['延平北路二段247巷','延平北路二段247巷2號，太平市場','民權西路236號','保安街49巷，廟埕前攤檔','大稻埕','迪化街一段203號','迪化街一段21號','永樂市場','永樂市場'],take='Two markets, a temple forecourt food walk, specialty shop and named stalls',parts=(520,),note='Addresses supplemented from the same article republished by 微笑台灣. The rice shop street number differs from G553. Confirm before travelling.')
omit('322 325 327 418','Single project, seasonal event, or fewer than three named visits.')
omit('397 406','Official promotional pieces covering already identified neighbourhoods and seasonal offers.')
omit('422 425 427 429 431 433 435-437','Listing or page shell, insufficient accessible text.')
trq(451,'S'*7+'RR'+'E'*4+'AAS','Double Square Gallery|Whitestone Gallery|Tina Keng Gallery|TKG+|FreeS Art Space|Project Fulfill Art Space|Dopeness Art Lab|Vinyl Decision|White Wabbit Records|Wonderful Theatre|Eslite Art House|SPOT Taipei|SPOT Huashan|Huashan 1914 Creative Park|Songshan Cultural and Creative Park|Taiwan Design Museum',loc=['Neihu']*4+['Zhongshan','Taipei','Taipei','Huashan 1914 Creative Park','Near NTNU','Ximending','Songshan Cultural and Creative Park','Former US diplomatic building','Huashan 1914 Creative Park','Zhongzheng','Xinyi','Songshan Cultural and Creative Park'],alt={1:'Double Square Gallery 双方藝廊',2:'Whitestone Gallery 白石畫廊',3:'Tina Keng Gallery 耿畫廊',5:'FreeS Art Space 福利社',6:'Project Fulfill Art Space 就在藝術空間',9:'White Wabbit Records 小白兔唱片',10:'Wonderful Theatre 真善美劇院',11:'Eslite Art House 誠品電影院',12:'SPOT Taipei 光點台北電影館'},take='Private galleries including Neihu, records and alternative cinema. Festivals omitted.',note='Verify current openings and programmes for small galleries and cinemas.')
trq(452,'E','Wellspring Theater|Umay Theater|Guling Street Avant-garde Theatre|Legacy Taipei|PIPE Live Music|The Wall Live House|Revolver|Two Three Comedy Clu b|Live Comedy Club Taipei',by='VISION',alt={8:'Two Three Comedy Club'},loc=['10F, Shuiyuan Market','Huashan 1914 Creative Park','Guling Street','Huashan 1914 Creative Park','Taipei Water Park area','Taipei','Taipei','Taipei','Taipei'],take='Theatre, live music and comedy stages',note='Look for dates, language, age restrictions and ticket requirements before a trip.')
trq(454,'R R R R S S S R S R R R R R E E','Topline Study Treasures|Kuo Tai Fine Art Service|Charleston Art|University Art Shop|Piaopiao Gallery|San Galerie|Yiyun Art|Leica Store Taipei Qingtian|Teh-Chun Art Gallery|Eslite NTU Store|Tonsan Bookstore|SMC Books|Yabook|Fembooks|Witch House|Backstage Café',loc=['Heping East Road']*3+['Jinshan South Road','Yongkang Street','Chaozhou Street','Qingtian Street','Qingtian Street','NTNU campus','NTU area','Lane 333, Roosevelt Road','Lane 283, Roosevelt Road','Lane 76, Xinsheng South Road','Lane 56, Xinsheng South Road','Ground floor, Fembooks building','NTU sports complex, Xinsheng South and Xinhai roads'],alt=dict(enumerate('蕙風堂 國泰美術社 彩逸美術社 大學美術社 一票人票畫空間 生活器物藝廊 異雲書屋 台北徠卡之家 德群畫廊 誠品書店台大店 唐山書店 南天書局 雅博客 女書店 女巫店 後台'.split(),1)),take='Two university neighbourhoods, including artists’ supplies, galleries, independent books and music cafés',note='Verify campus access and live performances. Cross-check older bookshop addresses.')
def nanmen():
 a=traddr(459)
 trq(459,'S A F F F R',[twa(459)[i]for i in (0,2,3,4,5,6)],loc=a,take='South Gate neighbourhood with reopened Nanmen Market, dumplings, soup, bar and confectionery',note='The rebuilt market is on Roosevelt Road. Do not assume older temporary-market stalls remain at their old addresses.')
nanmen()
omit('455','Same publisher, stops covered at greater length in G219, G348 and other district features.')
omit('338 441 443 444 449 457-458 461','Selected the more specific city guides for walking routes, crafts, cultural venues, nightlife and food instead.')

G(301,'R','Q sweet|Terra|Yu Chocolatier',loc=re.findall(r'\((台北市大安區[^)]{2,34})\)',fullbody(301))[:3],alt={1:'Q sweet 巧克力菁點',2:'Terra 土然巧克力專門店',3:'Yu Chocolatier 畬室法式巧克力'},by='Ami Barnes',take='Three Taipei addresses for Taiwanese craft chocolate')
def westgate():
 a=re.findall('Add[:：] *(.{2,105}?Taipei City)',fullbody(393))[:11]
 a.insert(1,'Hanzhong St. between Chengdu Rd. and Sec. 2, Hankou St.')
 assert len(a)==12
 M(393,'S A S R A F F F R F F E','//article//h2|//article//h3',r='2-6 8-13 15',loc=a,take='Ximending streets, retail, snacks, meals and a cooking class. Hotel, booking links and map omitted.')
westgate()
G(395,'S S F F A S',twa(395)[:4]+['Maji Square']+twa(395)[4:],loc=traddr(395),title=twtitle(395),by='Rick Charette',kind='City magazine',take='Six addressed stops on a Yuanshan and Dalongdong walk',note='Taiwan Scene explicitly credits TAIPEI. Counted under the municipal publication family.')
omit('287 403','Prioritised independent coverage. Shared hotpot stop and repeated performance venues. The music article credits TAIPEI.')

trq(445,'E','MAOXXI 毛系',tier='Reference',take='Tufting studio feature',note='Appointment required. Check session length and language before booking.')
trq(450,'E','Caomuzhushi 草木竹石',loc=['Dihua Street session, Dadaocheng. Venue varies.'],tier='Reference',take='Herbal cola class provider',note='The organiser has no permanent venue. Check the programme for the next session and its actual location.')
trq(453,'E','JIU ZHEN NAN (TAIPEI REGENT HOTEL STORE) 舊振南 ( 台北晶華店)',tier='Reference',take='Traditional pastry class, Taipei Regent store',note='Book ahead. The article describes a 90-minute session, primarily in Chinese with some English guidance.')
trq(456,'E','CHUZI Dialogue',alt={1:'CHUZI Dialogue 筑子'},tier='Reference',take='Bamboo basket weaving studio, also offering kintsugi',note='Confirm session date and whether the instructor can offer the class in English. See the same address in G499 for the café.')
trq(460,'E','Fleacise 蚤操染織',tier='Reference',take='Textile dyeing workshop',note='The article specifies advance reservations.')

