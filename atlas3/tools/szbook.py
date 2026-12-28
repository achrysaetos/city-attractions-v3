"""Shenzhen, checks against the sealed guide corpus and independent location review."""
from holiday import *
from timing import china
a=Edition('sz')
z=apply(a,{'gy1195947'},notes={'gy1195947':'Kempinski Hotel Shenzhen is a meeting option for this CHINA Vistas tour. Its stated itinerary ends near Talent Park.'})
a.put('reject',['gy1195947','The CHINA Vistas tour starts at the same hotel and offers a similar robotaxi and drone outing. Keep the better-rated Gen-Z tour and record both independently.'])
a.put('rename',['w407462','w407462'])
a.put('types',['w407462','S'])
a.put('join',['c11318970','t3481839'],['c10561566','t4692189'],['c15066904','t12685065'])
a.put('reject',['w407462','The listing covers the office tower. Free Sky on the 116th floor has its own reviews and a specific public visit.'],['c15066904','The stadium campus has a short sports calendar. The ratings for the architecture and the wider complex do not establish a separate regular activity.'])
a.put('why',['c15066904','The Universiade Center architectural listing sits just 79 metres from the Google campus marker at 3001 Longxiang Avenue. These are the same stadium complex.'],['w407462','The office listing covers a whole tower. Withhold its 706 reviews when scoring Free Sky.'])
a.edit('c46835160','Two specific observation deck listings support the view from the 116th floor even when the separate rating for the office tower is removed.',tip='Choose a clear day and use the observation entrance at 5033 Yitian Road. Buy the deck ticket after checking the haze.')
a.edit('w7009247','The curved glass Building 2 at 1015 Huaqiangbei Road specialises in gadgets. The complex also includes separate parts markets. Keep the specific building at this address.',name='Huaqiang Electronic World, Building 2',native='华强电子世界（深圳二店）',tip='Take Exit A on Line 2 or E2 on Line 7 at Huaqiang North. Look for 二店 on the curved glass building at 1015 Huaqiangbei Road. Try a working model before buying.')
a.put('address',['w7009247','深圳市福田区华强北路1015号 华强电子世界深圳二店'])
a.pin('c10762987','w359287997','Tourism information centre by the DJI pavilion, a short walk north of Shenzhen Bay Park station. The former pin sat by a clubhouse well west of the creek lanes.')
a.edit('c10762987','The tourism information centre by the DJI shop is 180 metres south of the Meandering Creek shops. It makes the walk from Shenzhen Bay Park station easier to follow.',tip='From the tourism information centre by the pyramid-shaped DJI building, head north into the creek lanes. Turn west along the lagoon to see the bridges from the water’s edge.')
a.edit('c11318970','The two records name the main branch at number 99. One gives Zhongxing Road and one Leyuan Road. A branch guide places it on Leyuan and the dining listing lies 33 metres from that junction.',name='Jindaoyuan, Luohu main shop',tip='Find 金稻园砂锅粥 by the junction of Zhongxing and Leyuan roads. At supper, agree on the size and price of the crab first. Add a plate of Puning fried tofu.')
a.put('address',['c11318970','罗湖区中兴路99号（近乐园路口）金稻园砂锅粥总店'])
a.edit('c258103','The city records a 1992 Shenzhen debut for the brand. The branch is independently reviewed, but there is no claim that this dining room was the original one.',why='A Shenzhen dim sum institution serves peppery XO turnip cake and roast pigeon above the Dongmen market lanes. Finish with buns filled with warm, runny salted yolk.')
a.pin('c94560231','w902736739','Meet at the visitor centre east of the Bay Opera. Use the public promenade heading west towards the beach.')
a.put('address',['c94560231','深圳市宝安区欢乐港湾游客中心，深圳滨海艺术中心东侧'])
a.present("""c94560231|A|12|OH Bay waterfront|欢乐港湾|Waterfront walk|On the western side of this public waterfront, the path curves past the sweeping roof of the Bay Opera towards a small beach and a skatepark by the water.|Start at the visitor centre and go west past the arts centre. Follow the promenade towards 港湾沙滩. The wheel is at the other end and needs its own ticket.|https://www.amazingshenzhen.com.cn/content/2023-05/29/content_30246965.htm|The western walk works without riding the wheel or shopping. The reviews cover the whole precinct. The cultural park, performance building, beach and skatepark give the walk its own purpose.
c92626|S|12|Lychee Park|荔枝公园|Garden and skyline|Moon bridges, lychee trees and a lakeside reading room frame two towers from different eras of Shenzhen. At dusk birds settle on the island below KK100 and Shun Hing Square.|Start at Hongling station, Exit F. Walk south through the groves to the book pavilion by Lihu Lake. Look back across the roofline for the towers.|https://www.amazingshenzhen.com.cn/content/2025-12/11/content_31807481.htm|Three separate listings support the old garden. The sight line from traditional pavilions to successive generations of towers offers a distinctive view at water level in the middle of the city.
c10558972|S|21|Yangtai Mountain Forest Park|阳台山森林公园|Reservoir trail|A wooded path above the reservoirs leads to viewing platforms on the flank of the tallest mountain in western Shenzhen. At Half Moon Corridor the canopy opens to the water below.|Take Exit A at Yangtai Mountain East. From the Dalang memorial square follow the signed greenway past 观湖亭 to 半月廊 and retrace your steps. Bring water and keep to marked paths.|https://www.amazingshenzhen.com.cn/content/2026-04/02/content_32002027.htm|The first check focused on the summit. The eastern forest walk pairs reservoir views with a succession of platforms on the greenway. It has a different purpose from climbing Wutong or visiting Fengyan Temple.
c10561566|F|12|Chaotai, Chegongmiao|潮泰牛肉火锅（车公庙店）|Beef balls and noodles|At this Shenzhen beef specialist, the spring of hand-formed meatballs sets off the soft rice noodles. The kitchen stir-fries them two ways, dry or in a glossy sauce.|At 23 Tairan Seventh Road, near the Sixth Road junction, try the beef balls and a plate of 干炒牛河. With a group add the saucier 湿炒牛河 for comparison.|https://you.ctrip.com/yougourmet/restdetail/shenzhen26/10561566.html|The branch menu and a specialist guide confirm a strong reason to order here beyond sliced beef. The second listing uses the adjacent Tairan Sixth and Seventh Road junction, within 35 metres of number 23.""")
a.pin('w6588524','n9310728711','Start at Huaxin station at the northern end of the electronics district. The walk continues south to SEG Plaza.')
a.put('address',['w6588524','福田区华强北路北端（华新站）'])
a.edit('w6588524','The northern start leads directly to the gadget shops and south to SEG Plaza, avoiding a backtrack after breakfast.',tip='Start at Huaxin station and go south along Huaqiangbei Road. Compare the handset counters at Yuanwang Digital Mall with the component shops near SEG Plaza.')
a.pin('c83255','n12974897254','The east gate leads to the lotus ponds. The park map and the active annual timetable support a public visit despite a closure flag on one directory.')
a.put('why',['c83255','A municipal lotus festival and the annual Ctrip timetable support public access despite the Google closure flag. Keep all three ratings and mark the east entrance.'])
a.legs2("""The electronics trade|Start with morning tea near Huaxin. Walk south on Huaqiangbei Road to see the phone resellers. Look for the curved glass of Building 2 at 1015 and try the finished gadgets. Continue south to SEG for components.|c258040 w6588524 w7009247 w147897
An evening in Dongmen|Explore the market lanes east from Laojie. Leave room for a shared pot of seafood congee at the junction of Zhongxing and Leyuan roads. Check the crab price by weight before ordering.|c10558976 c11318970
The tidal edge|Time the mangrove shore for low tide. Head west to the bay promenade by Shenzhen Bay Park station, then cross via the marked pedestrian route to the tourism information centre and DJI pavilion at OCT Harbour. Follow the creek into the restaurant lanes.|c83246 c18119222 c10762987
Two views of Luohu|Enter Lychee Park from Hongling and head to the book pavilion on Lihu Lake. Pick out the tapered top of KK100 across the water. Leave the park on the southeast side and cross at the lights for the St. Regis in the tower. Reserve a window table upstairs to see the lake from above.|c92626 t4861892
From the wheel to the water|Start at Linhai station and ride Bay Glory for a look at the curve of the shore. Continue west to the OH Bay visitor centre, pass the Bay Opera and follow the promenade to the beach. If the wheel is shut, the walk still works on its own.|c112647075 c94560231
Above and below the tower|Reserve a dim sum lunch on the third floor of the Four Seasons before walking west to the 116th-floor lookout at Ping An. On a clear day you can trace the way down to Hong Kong. Take a break by the sunken square at COCO Park after the descent.|c11336439 c46835160""")


a.permits("""c83255|Lotus season and access|-|A directory flags a closure. The city promoted a June 2026 lotus festival here and the park listing gives year-round hours. Confirm the gate and the bloom before travelling.
c10558972|Marked trails only|-|Go early in daylight. Check trail notices on arrival and turn back at Half Moon Corridor. The full greenway is nearly 28 km.
c83246|Public shore only|https://www.amazingshenzhen.com.cn/content/2023-06/06/content_30259029.htm|Stay on the public waterfront. Admission to the separate Futian reserve is limited and requires a reservation.""")
china('sz',"""c79101|Early close on 5 February|2027年2月5日|On 5 February 2027 the listing gives 4 pm for last ticket sales and 5 pm for closing. Check the ride schedule separately.
c75867|Holiday show times|2027年1月3日|Special evening hours run through 3 January 2027. Check that day’s programme if you want a particular performance or drone display.
c75869|Evening tickets|夜场入园时间调整为18点|Night ticket holders can enter from 6 pm through 31 December 2026. Confirm times for later dates separately.
c112647075|Tuesday maintenance|每月最后一个周二|The wheel normally starts at 2 pm on Tuesdays and 6 pm on the last Tuesday of the month. Check for any change to the inspection day.
c151345745|Booking ID|实名制入园|Use the name on your ID when booking and take that ID along. Check whether the pass covers skiing or the snow play zone.
c140784214|Reserve before travelling|周一 不开放|Use the museum’s WeChat account 深圳自然博物馆 for booking. It usually closes on Mondays outside holidays and school breaks.
c150197767|Reserve exhibition halls|周一闭馆|Use the museum’s WeChat account szstm1988 to reserve the exhibition halls. The usual Monday closure has exceptions for public holidays.
c83429|Gallery hours|16:30停止入园|The listing gives last admission at 4.30 pm and closing at 5 pm. The museum normally closes on Mondays.
c111985046|Confirm the sailing|官方小程序|The published hours cover the terminal. Use the operator’s booking programme to confirm the bridge route, departure and boarding time.""")
a.remarks("""c112647075|Use Linhai station for the eastern side of OH Bay. Time the ride for dusk to see the buildings on the bay light up.
c151345745|Take Line 20 to Convention and Exhibition City. Leave time to collect your equipment and get changed before taking the cable car.
c140784214|Take Line 16 to Shabo, Exit C, or the SkyShuttle to Natural History Museum West. Leave time for the roof garden on the way towards Yanziling Park.
c150197767|Take Exit D at Guangming station. Allow time for the interactive technology exhibits upstairs.""","Separate arrival and visit advice from alerts about bookings, schedules and closures.")
from csv import DictReader
pages={int(x['guide'][1:]):x['url']for x in DictReader((ROOT/'books/sz/ledger/frozen/articles.csv').open(encoding='utf-8-sig'))}
def source(g,name,i,detail,k):
 a.discovery([[g,name,pages[i],"2026-12-27",detail,k]])
source('S','Longhua greenway',460,'The Dalang route starts at the memorial square and passes 观湖亭, 龙溪桥 and 半月廊 before continuing to Lengshuikeng Reservoir. The entire route to Longjun Garden takes most of a day.','c10558972')
source('S','Yangtai Mountain East',494,'The public guide suggests the greenway and Half Moon Corridor from Yangtai Mountain East station, Exit A.','c10558972')
source('A','OH Bay cycle route',492,'A waterfront greenway links the cultural park with several other parks to the east. The west side of the OH Bay frontage continues beyond the arts centre.','c94560231')
source('F','Chaotai branch and beef balls',324,'Chegongmiao is listed at 23 Tairan Seventh Road. The guide distinguishes the handmade balls and beef cut at the counter.','c10561566')
source('F','Jindaoyuan in Luohu',177,'The guide uses Leyuan Road and recommends a clay pot of crab and prawn porridge for supper. The main listing places the shop on the Zhongxing corner.','c11318970')
source('S','Public shore birdwatching',423,'Advice for the migration season includes the mudflats on the south side of the coastal park. Separate rules apply to the nature reserve.','c83246')
source('S','Pingshan visit',794,'Ticketing uses the museum’s WeChat account. The guide gives Line 16, Shabo Exit C and the SkyShuttle stop at Natural History Museum West.','c140784214')
source('A','Dapeng food and coast',647,'Cross Pengfei Road for an optional walk to the former fishing settlement. It is a useful addition to the fortress visit.','c83236 c18126843')
a.discovery(['S|Lychee Park and Lihu Bookhouse|https://www.amazingshenzhen.com.cn/content/2025-12/11/content_31807481.htm|2026-12-27|The reading room looks out towards Shun Hing Square and KK100. Birds return to the central islet at dusk. Use Hongling Exit F.|c92626',
'A|OH Bay and Bay Glory|https://www.amazingshenzhen.com.cn/content/2023-05/29/content_30246965.htm|2026-12-27|The wheel and the arts centre share a stretch of parkland with two waterfront commercial areas.|c94560231 c112647075',
'A|Western end of the waterfront|https://www.openstreetmap.org/way/953927351|2026-12-27|The beach and skatepark lie west of the Bay Opera. The wheel is on the eastern side.|c94560231',
'F|Hand-cut beef and rice noodles|https://you.ctrip.com/yougourmet/restdetail/shenzhen26/10561566.html|2026-12-27|The Chegongmiao kitchen lists both dry and sauced rice noodles and its own beef balls.|c10561566',
'F|Tang Palace|https://www.amazingshenzhen.com.cn/content/2023-05/12/content_30222742.htm|2026-12-27|The local history dates Tang Palace’s first Shenzhen site to 1992. It does not confirm the original address.|c258103',
'F|Leyuan Road at Zhongxing Road|https://www.openstreetmap.org/node/348421871|2026-12-27|The named crossing is about 33 m from the main branch. The two forms of the address share the number 99.|c11318970',
'F|Tairan Sixth and Seventh roads|https://www.openstreetmap.org/node/7973259342|2026-12-27|The junction on the second branch listing is within 20 m of the Ctrip point.|c10561566',
'S|Forest walk near Yangtai|https://www.openstreetmap.org/node/10815798145|2026-12-27|Half Moon Corridor is south of the memorial and southeast of the lake viewpoint. Use the established trail to reach it.|c10558972',
'A|Universiade campus|https://www.amazingshenzhen.com.cn/content/2023-05/23/content_30192839.htm|2026-12-27|The stadium, gymnasium and pool are part of a single campus on Longxiang Avenue.|c15066904',
'F|Peat relocation|https://www.amazingshenzhen.com.cn/content/2025-07/09/content_31594216.htm|2026-12-27|The operator moved to One Avenue. The western Google point and an undated address cannot establish popularity at the current home.|w1482746',
'R|Huaqiang Electronic World|https://www.amazingshenzhen.com.cn/content/2025-07/04/content_31595474.htm|2026-12-27|The second branch near Huaqiang North sells gadgets. The first stands by Huaqiang Road station and sells electronic components.|w7009247',
'R|Pink Street|https://shenzhenshopper.com/2763-mixc-shenzhen-bay.html|2026-12-27|A passage from the basement at Shenzhen Bay MixC leads to secondhand books and preserved foods. The address is near Talent Park.|w7686473 c55921189',
'R|COCO Park|https://shenzhenshopper.com/77-coco-park.html|2026-12-27|The sunken square is a short walk from Ping An tower. The retail complex and the bar street are separate.|c10568443 c46835160'])


for keys,note in [
 ('c11318843 t3481313','Both give Shidai Plaza, third floor, at 1008 Jintian South Road. Neither source clears the count threshold.'),
 ('c15554242 t10586358','The Longhua COCO City restaurant at second-floor unit 012A has a second exact-branch listing. This is different from the guide’s Maoye Tiandi shop.'),
 ('c258161 t3481312','The two records cover floors one to three of Yuehai Mansion on Nanhai Avenue. The shifted second pin is less precise than the written address.'),
 ('c16951374 t3481598','The ground floor at Xilong Mansion on Renmin South Road identifies the Guomao shop. Keep the Chegongmiao branch separate.')]:
 a.put('join',keys.split());a.put('why',[keys.split()[0],note])
for k in 't3374094 t5115554 c67818278'.split():
 a.put('types',[k,'A'])
a.put('reject',['c156471866','The listed season runs from 30 October to 31 December. The single 5.0 average from 168 reviews gives little assurance of an equivalent visit on a future date.'],['c13652824','Both guides cover the same outlet village at Dameisha. The useful bargains depend on changing stock. The beach gives a better reason to travel this far.'],['c18126843','The guesthouse lanes are a good extension after the fortress, especially at sunset. The beach offers little to distinguish a day trip beyond a meal and a stroll.'],['c10558971','Current reporting confirms a robotic whale shark, but review pages can span two generations of this aquarium. The 3.9 and 3.4 secondary averages and uncertain mix of visits weaken the case for a long journey.'])

