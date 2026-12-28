
def fullbody(n):return string(article(n))
def pins(n):
 return re.findall('📍(.{2,32}?)(?= 📞| 🕐| ☎| 📆| ★| 🌟)',' '.join(cc(n,'//article//div[@class="entry-content"]')).split('大台北美食旅遊資訊')[-2])
def twn(n):
 return re.findall(r'(?:地址|地點)\s*(?:[:：｜])\s*(?:1\d{2,6}(?:台灣)?)?([台臺]北市.{1,34}?)(?= [\u4e00-\u9fff]{1,6}(?:話|：|｜|:)| (?:營業|電話|開放|完整|時間|FB|週|聯絡|星期|官網|網址|交通|公休|地圖|預約|煥民新村))',fullbody(n))
def dtmeta(n):
 return {k:t[0][:10].replace('/','-') for k,x in (('date','published'),('changed','modified'))if(t:=article(n).xpath(f'//meta[@property="article:{x}_time"]/@content'))and re.match(r'^\d{4}[/\-]\d\d[/\-]\d\d',t[0])}
def taiwan_places(n,t,names,*,loc=None,**kw):
 names=terms(names)
 if loc is None:loc=twn(n)
 assert len(loc)==len(names),(n,len(names),len(loc),loc)
 zh(n,t,names,loc=loc,**kw)
def walker(n,t='F',**kw):
 names=[x.split(' 位置資訊')[0].strip()for x in cc(n,'//h2|//h3')if x.endswith('位置資訊')]
 taiwan_places(n,t,names,**kw)
def ready(n,t,names,**kw):
 m=re.search(r' 作者 (.{1,23}?) (20\d\d-\d\d-\d\d)',fullbody(n))
 if m:kw['by']=m[1]
 taiwan_places(n,t,names,**kw)

zh(142,'A F F F F F','延三夜市|施家鮮肉湯圓|魏祥記純糖麻糬|保記小籠包-創始店|金樺城鵝肉担-延三店|林記牛肉麵',loc=['台北市大同區延平北路三段']+['延三夜市，大橋頭站']*5,take='Market and five specialist food stops. A mismatched cold noodle caption was not counted.')
zh(150,'F','陳家涼麵|謝家川味涼麵|廣一涼麵|京華涼麵|戴記福建涼麵|屏東任家涼麵台北分店|新娘子麵店小吃|阿成川味涼麵|潑辣涼麵|劉媽媽涼麵|柳家涼麵',loc=['南京三民站，中華開發','南京三民站，291巷菜市場','小巨蛋，松山新城','京華城，松山文創','民生社區新中公園','南京三民站，三民游泳池','寶清公園','小巨蛋站','小巨蛋站','國父紀念館站，松山文創園區','南京三民站，松山文創園區'],take='The Songshan comparison only. Skips Chiayi and overseas entries.',note='Landmarks in the list refer to vicinity. Some shops sell noodles only at night.')
zh(168,'A S F F F F F F','松山文創園區|不只是圖書館|In Between|三徑就荒|十二籃粥火鍋|宋廚菜館|Hërs biströ|One Good烤肉飯',loc=['松山菸廠','松菸北側澡堂','誠品行旅','松山文創周邊','逸仙店','松山文創周邊','松山文創周邊','松山文創周邊'],take='Former tobacco factory and bathhouse library plus walkable meals and tea. Excludes lodging and overlapping cold noodles.')
zh(180,'F','光點珈琲時光|小器食堂華山店|光合箱子|一碗來|SipSip|Simple Kaffa興波咖啡|Paper St. 紙街咖啡|特有種商行|哈亞極品咖啡|叁四町|義麵坊華山小酒館|辰園|請客樓|龍門客棧餃子館|勺勺客陝西菜館兒|老楊滷味|阜杭豆漿',loc=['華山文創園區']*5+pins(180),alt={10:'華山町餐酒館 參四町'},take='Food inside and near Huashan, excluding lodging')
zh(185,'F','雍翠庭|竹子湖黑木屋餐廳|C’est Bon|喜歡廳|月兒彎彎涮涮鍋|奇岩一號川湘料理|口口香小吃|臥籠崗天然酵素包子|甘味坊日式茶屋',loc=['北投麗禧溫泉酒店','竹子湖','北投麗禧溫泉酒店','北投大地酒店','北投大地酒店','北投大地酒店','北投區','芝山一帶','竹子湖'],take='Beitou meals including separately named restaurants at hot spring hotels. No overnight stays.',note='Check eligibility of non-guests and book hotel dining rooms.')
taiwan_places(190,'F','老木小店|小李麵食專賣店|財神台南擔仔麵|小王記麵食館|李大姐便當店|六丁目咖啡',loc=pins(190),alt={5:'李大姊便當店',6:'六丁目 cafe'},take='Six spots on or beside Xinzhong Street in Minsheng Community')
zh(195,'F','Que原木燒烤餐廳|南港板前屋|藏壽司|東方樓頂級粵菜|粤亮廣式料理|22:02火鍋樂活南港店|WIRED CHAYA茶屋南港店',loc=['台北松山意舍酒店','南港區','南港CITYLINK店','台北漢來大飯店','台北六福萬怡酒店','CITY LINK C棟10樓','CityLink A棟2樓，蔦屋書店'],take='Nangang station, shopping centre and hotel dining. Repeated venue consolidated.',note='The barbecue entry describes takeaway at an earlier date. Confirm current service.')
zh(283,'F','天仁喫茶趣|龍都酒樓內湖店|茹絲葵經典牛排館|欣葉鐘菜|點水樓大直店|高雄黑輪大王',loc=['內湖','內湖','大直旗艦店','大直','大直','大直站2號出口'],take='Neihu and Dazhi dining. Dazhi is part of Zhongshan District.')
omit('156 162 174','Broad collections of links to individual dining reports. Selected smaller neighbourhood walks and comparisons by the same writer instead.')

walker(272,take='Seven tangyuan shops or stalls, including night market locations',note='A holiday feature. Confirm seasonal availability.')
taiwan_places(282,'F',[x.split('：')[-1]for x in cc(282,'//h2|//h3')if '內湖素食#' in x],take='Eight Neihu vegetarian restaurants. Check ingredients and opening days.')
walker(289,'E S S S S S S S S',take='Nine city locations for seasonal foliage in Beitou, Shilin, Da’an and Neihu',note='Colour varies with the season. Use public vantage points.')
walker(392,take='Seven meals around Jiantan, Shilin')
taiwan_places(402,'F',[x.split('：')[-1] for x in cc(402,'//h2|//h3')[:7]],take='Seven neighbourhood snacks and meals in Beitou')
zh(388,'A F F','東門中繼市場|東門城滷肉飯|羅媽媽米粉湯',loc=['台北市大安區杭州南路二段33號']*3,take='Rebuilt market’s temporary premises and two distinct food stalls',note='The guide also mentions 黃媽媽. The rice noodle stall retained here is the one identified by the title and menu as 羅媽媽. Verify stall signs.')
taiwan_places(389,'F R F','ART BAR 藝術家的酒吧|重本書店 Weight Books|厭世會社 The Misanthrope Society',date='2026-12-20',take='Three Taipei City bookshops and bars in Beitou, Zhongshan and Gongguan. Hsinchu and Kaohsiung omitted.')
ready(398,'F',[x.split('：',1)[1]for x in cc(398,'//h2|//h3')[1:7]],take='Six cafés at and around Songshan Cultural and Creative Park, excluding the temporary exhibition')
ready(407,'S E F S A S','蟾蜍山大客廳|123 玩土趣工坊|Coffee Commons 蟾蜍山食聚所|景三 Kíng Suann|寶藏巖國際藝術村|自來水園區',take='Four Huanmin New Village stops and two neighbouring cultural visits',note='Confirm the pottery session and opening days of independent spaces.')


def streets():
 a=twn(303)
 assert len(a)==23
 a.insert(14,'赤峰街，舊目立屋樓上')
 a.insert(20,'中山區中山北路二段44巷21-4號')
 a[7]='赤峰街16-7號（文章導航提示）'
 names='Irisgarden中山店|OH!HER中山旗艦店|mitty 中山二手古著服飾|香蕉貓|CHU ACCESSORY|KlassiC.|PAR STORE|舊目立屋|小器生活 赤峰28店|Everydayware & co|SNAPPP寫真私館AKA赤店|Insane 21 Toys|登波咖啡|點冰室·ジャビン|卜卜商店|真鯛らーめん 麺魚 & 中華そば 満鶏軒 中山店|二屋牡蠣拉麵|KATSU鑫豬排蓋飯|金孫韓廚|擼LALA Sweets 南西店|伊良可樂 IYOSHI COLA|心中山線形公園|赤峰街|巨力汽車音響|Volcano Studio'
 taiwan_places(303,'R'*12+'F'*9+'SASE',names,loc=a,**dtmeta(303),take='Zhongshan and Chifeng shopping, food and photo stops as individually headed. Captures address information only from embedded cards.',note='The guide lists two conflicting ways to locate 舊目立屋. Verify with the shop. 卜卜商店 shares the building. 巨力汽車音響 is an exterior photo stop.')
 a=twn(411)
 assert len(a)==10
 a[3:3]=['大同區安西街','台北市大同區民樂街66號後棟']
 taiwan_places(411,'F',[s.split('｜',1)[1]for s in cc(411,'//h2')if s.startswith('大稻埕酒吧推薦｜')],loc=a,**dtmeta(411),take='Twelve bars in Dadaocheng',note='Check evening opening, directions to upstairs or rear units and reservation rules.')
 a=twn(416)
 a.insert(5,'台北市大安區復興南路一段219-2號5樓')
 taiwan_places(416,'F',[s.split('｜',1)[1]for s in cc(416,'//h2')if s.startswith('台北日咖夜酒推薦｜')],loc=a,**dtmeta(416),take='Daytime cafés with evening bar service. Verify each service window.')
 a=twn(423)
 h=[s.split('｜',1)[1]for s in cc(423,'//h2')if re.match('北投(?:美食|景點|泡湯)推薦｜',s)]
 taiwan_places(423,'F'*6+'S S E E E S E E',h[:6]+h[7:],loc=a[:6]+a[7:],**dtmeta(423),take='Beitou small meals, tea, outdoor stops, foot bathing and named spa options for day use. Museum excluded.',note='Check bathing access and reserve the appropriate day programme before travelling. See G233 for separate museum and public hot spring closures.')
streets()
def chifeng_coffee():
 z=[x for n in [394,404]for x in cc(n,'//h3')if not x.startswith(('儲存','新增'))and'？'not in x]
 assert len(z)==9,z
 taiwan_places(394,'F R F F F F F F F',z,loc=twn(394)+twn(404),parts=(404,),**dtmeta(394),take='Both parts of a single Chifeng coffee and books feature counted together',note='Original 2021 series. Check for changes of operator or address.')
chifeng_coffee()
walker(410,take='Seven neighbourhood meals in Neihu, including Donghu')
ready(419,'F','香港鑫華茶餐廳|錐子日式可麗餅|天津蔥抓餅|搖滾牛冰淇淋專賣店',take='Four long-running stops near Yongkang Street')

