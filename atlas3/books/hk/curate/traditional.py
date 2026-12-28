
def wkraw(n):
 s=string(article(n).xpath('//article')[0])
 return re.findall(r'(?:名稱|店名|餐廳|食店|商舖|食肆|商店|餐廳名稱)：(.{1,45}?) 地址：(.{2,87}?)(?= (?:前往|\(地圖|電話|營業|價錢|價格|查詢|詳情|網址|人均|其他))',s)


def whguide(n,types='F',r='',edits=None,**kw):
 cards=wkraw(n)
 if r:cards=[cards[int(i)-1]for i in ids(r)]
 for i,pair in (edits or {}).items():cards[i-1]=pair
 G(n,types,cards,lang='zh-Hant',title=h1(n),**kw)
wkold='Updated 2026 headline on an older guide. Check addresses and current tenants, particularly in malls.'
whguide(261,edits={1:('斗滾','西環山道54號適安大廈地鋪 / 佐敦道26E寶輝閣2樓'),10:('半島漁港/阿翁火鍋館','荃灣眾安街68號荃灣千色匯I 6樓')},by='新假期編輯部',take='Named chicken hotpot venues. Incomplete address for one additional branch omitted.')
whguide(272,by='新假期編輯部',note=wkold)
whguide(282,by='Sakura Mak',note='A traditional snake soup roundup. Check branch status and ingredients. Recommendations are the publisher’s.')
whguide(291,note=wkold+' 嘉發小食 is listed after a move.')
def tmfood():
 z=wkraw(299)
 z.insert(15,('The Cupping Room','屯門V City'))
 z[17]=(z[17][0],z[17][1].split('（')[0])
 G(299,'F'*10+'R'+'F'*10,z,title=h1(299),lang='zh-Hant',take='Twenty-one numbered entries identified in the text, despite the headline count.',note=wkold)
tmfood()
whguide(307,by='新假期編輯部',note=wkold+' Two similar Promenade names have different hotel addresses. The final bakery is a successor enterprise.')
whguide(319,r='1-8',by='Sakura Mak',take='Eight standing recommendations in Kowloon City. Limited hotel offers omitted.',note='Check closing times before going late at night.')
omit('313','2022 opening feature. Two brands at the same unit, little basis for current tenants.')
omit('325','Highly promotional copy focused on a public works programme. Seek independent walking routes instead.')
omit('121 123-131 133 136 137 142 145 158 160 166 223-225 230 232 233 235 237-239 242-244 250 252-253 255-258 265 267-269 276 278-279','Navigation hubs or feeds, not independent recommendation lists.')


ulpath='//div[@class="content-lazy"]'
def ulh(n):
 return [deindex(x.split('｜',1)[1]).strip() for x in cc(n,ulpath+'//h2')if '｜' in x]
def ula(n):
 return [re.split(r'（\d{4} \d{4}| （近',re.split(r'地址\s*[:：︰]',a,1)[-1])[0].strip()for a in cc(n,ulpath+'//p[contains(.,"地址")]')if re.match(r'^.{0,6}地址\s*[:：︰]',a)]
def ulg(n,t,h,**kw):
 G(n,t,h,lang='zh-Hant',title=h1(n),**kw)
def ugo():
 a=ula(288)
 loc=dict(zip([2,3,6,8,10,11,12,13,14,15,16,17,18,19],a[:12]+a[13:]))
 ulg(288,'E S E A S E E S A A S A E S S S A E A A','西高山|虎豹別墅|鯉魚門公園度假村|赤柱|饒宗頤文化館|VAR LIVE HK|魔鬼山|香港藝術館|西九文化區|汀九村|馬灣公園|深涌|大埔蝶豆花園|彭福公園|慈山寺|嘉道理農場暨植物園|下白泥|香港迪士尼樂園|愉景灣|大澳',loc=loc,take='Named weekend stops excluding overnight glamping',note='Check registration for day activities, guided heritage visits and temple access.')
ugo()
def indoors():
 a=ula(296)
 a.insert(11,'九龍長沙灣道680號麗新商場102舖')
 a.append('荔枝角長沙灣道680號麗新商業中心1樓')
 names=ulh(296)
 assert len(a)==len(names)==38
 ulg(296,'E'*9+'SSESSS'+'E'*20+'FFF',names,loc=a,take='Indoor sports, exhibitions, workshops, ice rinks, bowling, karaoke and themed cafés',note='Verify opening times, class booking, club membership and age rules directly. No offers counted.')
indoors()
ulg(304,'A A S S S S A S S S A E','下白泥|愉景灣|海濱白教堂|海下灣海岸公園|迪欣湖|河背水塘|西九文化區|M+博物館|赤柱美利樓|PMQ元創坊|堅尼地城卑路乍灣海濱長廊|Bun’s 2020',loc=dict(zip([3,5,10,12],ula(304))),take='Specific date spots and the named roller rink. General workshop ideas omitted.')
ulg(311,'E',ulh(311),take='Twenty named hikes or walks, retaining combined itineraries as one route',note='No assumed difficulty rating or permission for restricted sites. Confirm weather, current country park advice and trail access.')
ulg(317,'S',ulh(317),loc=ula(317),take='Named picnic places with addresses')
def dbay():
 a=ula(323)
 ulg(323,'S E S S A A S F F',"大白灣|沙灘兒童遊樂場|海濱玻璃白禮堂|歐陸鐘樓|心鎖長廊|愉景廣場|聖母神樂院|D'Deck|Koh Tomyums",loc={1:a[0],3:a[1],4:a[2],5:a[3],7:a[4],9:a[5]},take='Discovery Bay day outings and a specific Thai meal',note='Check current public access at the chapel and monastery. Omits hotel deal.')
dbay()
ulg(329,'A A S S S S S S E A A A A','赤柱|太平山頂白加道|舂坎角公園|西貢清水灣大坳門|河背水塘|下城門水塘|烏溪沙泥涌石灘|龍翔道觀景台|大帽山|南生圍|屯門浩和街|大埔大美督|石澳',take='Named scenic road trip stops excluding the airport maintenance zone and the general Lantau entry',note='Verify road access and legal parking. Some areas require walking from public access points.')
omit('333','Ticket package information supplied by KKday.')
ulg(337,'S',ulh(337)[1:],loc=ula(337),take='Five public library buildings, with addresses',alt={1:'屏山天水圍圖書館'})

