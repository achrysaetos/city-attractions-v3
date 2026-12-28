"""Taipei. Final comparison with guides, venue notices, secondary checks and exact entrances."""
from siteedit import *
a=Edition('tw')
import csv
g={int(r['guide'][1:]):r['url'] for r in csv.DictReader((ROOT/'books/tw/work/guides.csv').open(encoding='utf-8-sig'))}
a.put('rename',['t12238894','t12238894'])
a.put('types',['t12238894','S'])
a.put('reject',['t12238894','The map reference is near the previous AMA Museum location. Use the rating anchored to the new fifth-floor address.'])
a.put('join',['w723196','t10791568'])
a.put('reject',['w723196','The residence at Wenzhou Street is a real match but its visit ratings and count still miss the threshold.'])
a.pin('w82849','n1996511966','The market junction of Jingmei Street and Lane 103, Jingwen Street.')
a.pin('w4936732','n9419810162','At the noodle counter on Lane 215 just south of Zhongxiao East Road.')
a.pin('w126737','w1303042472','The walled garden to the side of the National Palace Museum. Approach by the museum’s main gate.')
a.put('address',['w126737','221 Zhishan Road Section 2, Shilin, Taipei'],['w4936732','23 Lane 215, Zhongxiao East Road Section 5, Xinyi, Taipei'],['w82849','Jingmei Street at Lane 103, Jingwen Street, Wenshan, Taipei'])
for k,role,lab,lat,lon,ident in rows('independent/islands/tw.start.tsv'):
 if k=='w5659732':lab='Lane 243, Jingxing Road, at the foot of Xianjiyan'
 a.start(k,ident,lab,role)
a.start('w79409','n2612435156','Baoqing Road and Bo’ai Road for Gate 3','Approach')
a.discovery([x for x in rows('independent/islands/tw.discovery.tsv')if x[-1]!='-'and all(k in a.d for k in x[-1].split())])
a.discovery([
 'S|Taipei 101 Observatory|https://www.taipei-101.com.tw/en/observatory|2026-12-27|Correction to the earlier floor note. Both language versions of the operator page direct visitors to the ticket counter on 1F of the office tower. The floor index alone still lists 5F.|w116931',
 'S|Nung Chan Monastery|https://ncm.ddm.org.tw/xmnews/cont?xsmsid=0K316647902783935953&sid=0Q292331017381136191|2026-12-27|The notice states that the whole monastery is closed to visitors during the retreat from Friday 25 December through Tuesday 29 December.|w126730',
 'S|Zhishan Garden|https://www.openstreetmap.org/way/1303042472|2026-12-27|This separately mapped garden by the museum holds the Brush Washing Pond w262378405, Jade Bridge pavilion w262378403 and Orchid Pavilion w397899262.|w126737',
 'A|Jingmei Night Market|https://www.openstreetmap.org/node/1996511966|2026-12-27|The Lane 103 junction sits between the Shanghai bun shop n4007798813 and tofu pudding n12063232595. A braised snack shop is marked at n11392563203.|w82849',
 'F|Bandao Beef Noodle|https://www.openstreetmap.org/node/9419810162|2026-12-27|The Chinese shop label matches the recommendation, within four metres of the restaurant listing off Zhongxiao East Road.|w4936732'])
for n,cat,key,title,info in [
 (55,'F','w4936732','Bandao Beef Noodle','The writer singles out this counter near City Hall for the unusually large cuts of beef in the bowl.'),
 (236,'S','w126737 w953','Palace Museum and Zhishan Garden','A December update recommends a walk in the garden while the grounds are open. It also places the Jadeite Cabbage in Chiayi through 7 March 2027.'),
 (548,'S','w126737','Zhishan Garden','The Chinese text recommends a walk beside the fish ponds in the Song- and Ming-inspired garden, separately from Zhide Garden.'),
 (78,'A','w82849','Jingmei Night Market','The writer distinguishes its regular neighbourhood trade from the visitor markets farther north.'),
 (409,'A','w82849','Jingmei Night Market','An independent walk describes practical household wares, students, the daytime market and a series of food addresses including the bun stall on Jingwen Street.'),
 (222,'E','d1274742','EZ5 Live House','Taipei’s September 2026 feature confirms three-act evenings with a live band on Anhe Road. It gives an address and reports a nightly programme. Check the specific show.'),
 (83,'F','w6142712','Taiwanese Handmade Fruit Ice Cream','A detailed independent tasting describes a freezer of traditional fruit ices including custard apple at this specific stop on Linjiang Street. Treat the perfect aggregate as a rounded display.'),
 (65,'S','w116931','Taipei 101 Observatory','The December update describes the change in ticketing and a temporary closure of the 91st-floor deck.'),
 (218,'S','w116931','Taipei 101 Observatory','The Xinyi walk dates the move to the office tower to July 2026.'),
 (53,'S','w946','Zhinan Temple','The guide describes a closed main palace, other small shrines, a pond and an open view by the station.'),
 (67,'S','w467138','Bishan Temple','Work can block the principal viewing platforms.'),
 (417,'S','w126771','Jinmianshan Trail','The hiking account describes an exposed descent with ropes near Scissors Rock.'),
 (554,'S','w126746','Baishihu Suspension Bridge','A December 2026 visit guide dates reopening to November 2025 and supersedes an older closure report.'),
 (233,'S','w79342','Beitou Park','The museum in Beitou Park is expected to remain closed until October 2027. The park, thermal valley and separate Beitou Museum are different places.'),
 (242,'S','w79342','Beitou Park','A recent walking guide recommends the exterior of the hot spring museum while the building is under repair.')]:
 a.discovery([[cat,title,g[n],'2026-12-27',info,key]])
a.edit('w116931','Verified against the English and Chinese directions on the operator site, with a further check in two December updates. The old fifth-floor arrival instruction is obsolete.',tip='Go to the observatory ticket counter on 1F of the office tower. Check visibility before choosing a time and look for the suspended damper on the way down.')
a.edit('w419970','The second market lane gives an unambiguous endpoint.',tip='From Gongguan Station Exit 1, loop from Lane 78 around the colourful Shuiyuan Market building to the food stalls on Lane 90, Roosevelt Road Section 4.')
a.edit('d2723510','The operator prices its guided factory visit by group. Keep the shop usable for independent visitors.',tip='Compare Wenshan pouchong with a deeper roast of Tieguanyin in the shop. Book the factory tour in advance. The listed group rate is NT$4,000 for up to 20.')
a.edit('w116926','Give the actual entrance on the side street.',tip='Book a show and arrive early to watch the makeup. At 113 Zhongshan North Road Section 2, turn onto Jinzhou Street for the entrance.')
a.edit('w3996530','Use the full venue name and building number from the multi-room programme.',tip='Choose Legacy Taipei on the programme and head to central Hall 5A at Huashan 1914. Legacy TERA is across town in Nangang.')
a.edit('w952','The dragon platform and swinging ship are separate rides in the operator’s catalogue.',why='Children can ride the monorail, a carousel of sea creatures and a swinging treasure ship in a single compact park.')
a.edit('p13285644','The market traders have moved temporarily. Use the operator’s advertised meeting place in the area.',why='A private guide pairs scallion pancakes and braised pork with stories of Dongmen’s food lanes and the surviving Taipei Prison wall.')
a.edit('w126837','The hall requires a guided visit and identifies a narrow Saturday booking window.',tip='Confirm an individual Saturday tour before going up to Yangmingshan. Arrive in time for the ticket window and bring cash for the guided visit.')
a.edit('w126760','The older listing near Dihua Street is excluded from this location. The current Chengde Road listing clears the test on its own.',tip='Head to the fifth floor at 32 Chengde Road Section 3. Check the museum’s Tuesday to Saturday schedule for gaps between exhibitions.')
a.edit('w466433','Name the exact branch, without implying that the company began in Taipei.',why='Offset layers of timber give Kengo Kuma’s gallery on Jihu Road a rippling façade.')
a.edit('w79409','Add the specific gate and corner for visitors.',tip='Bring photo ID to Gate 3 at Baoqing and Bo’ai roads. Check the official calendar for a weekday morning visit or a longer tour on a designated open day.')
a.edit('w2321241','The original shop is down the road. Keep its takeaway reviews separate from the dining room at 277.',why='A short walk east of the original dumpling shop, the Xinsheng kitchen turns out bamboo baskets of finely pleated pork xiaolongbao.')
a.edit('w467493','The No. 105 review is for the takeaway counter. The two observations do not establish its founding date.',why='The Jilin Road counter sells goose from Yunlin sliced to order, with a choice of fragrant smoked skin or the subtler boiled version.')
a.edit('w1461747','Hankou Street lies a block north of the cinema strip.',why='A mock ticket booth near Ximen’s cinema strip leads to a bar where even the cocktail glasses play tricks on the audience.')
a.edit('d1274742','Taipei’s recent live-music feature confirms the nightly programme at this address. The old website has a hosting error.',web=g[222],tip='Confirm the lineup and cover charge at 211 Anhe Road Section 2. Allow time to hear several singers over the course of the evening.')
a.edit('w3605408','The official site describes the dry and broth stages of the dish.',web='https://www.1ping.com.tw/')
a.edit('v194587P2','Bike Works specifies the river path and the minimum age.',why='After a Taiwanese breakfast, ride between the produce stalls of Shuanglian and the trading houses of Dihua Street, with time on the Tamsui riverside bikeway.',tip='Book the four-hour, 15 km ride and meet by the blue sign on Lane 70. Riders aged 12 to 17 need a parent or guardian. Minimum age 12.',web='https://www.taipeibikeworks.com/tours/morning-tour')
a.edit('w3543000','Give the street number of the main store.',tip='From Dongmen Exit 5, look for 11 Lane 6, Yongkang Street. Compare the patterns on the stationery and the fabrics.')
a.edit('d13386185','The roaster’s booking page gives the full shop address.',tip='Reserve before visiting 19 Alley 3, Lane 236, Zhongxiao East Road Section 5. Check whether you can add the house tiramisu.')
a.edit('w471694','Specify the bus options and the last turn.',tip='Take the Br15 or S10 bus from across the road at Maokong gondola station. The teahouse is at 6 Lane 40, Zhinan Road Section 3.')
a.edit('w5659732','Lead to the Lane 243 entrance confirmed by the district.',tip='From Jingmei Station follow Jingzhong Street to Jingxing Road. Turn right for the arch at Lane 243 and climb the steps to the ridge.')
a.edit('w946','Renovation makes the principal hall an uncertain draw. The hillside paths and other shrines remain reasons to walk here.',tip='Leave the gondola at Zhinan Temple Station for the pond and small shrine east of the exit. Follow the marked paths to whichever halls are open.')
a.edit('w467138','The platforms can be restricted during works.',tip='Take the hill road up from Neihu and visit the main hall. Check the platform signs before setting out for the viewpoint.')
a.edit('w126771','The direct account describes a strenuous rope section.',tip='From Lane 136, Huanshan Road Section 1, expect a steep, exposed scramble with fixed ropes. Allow daylight for the descent and avoid wet rock.')
a.edit('w1145153','Make weekday and weather restrictions clear without guessing the current Monday exceptions.',tip='Board by Taipei Zoo. Check wind and maintenance notices, especially for Mondays. Glass-floor cabins have a separate queue.')
a.permits(f"""w116931|Outdoor deck works|{g[65]}|The December guide reports work on 91F into January 2027. Plan around the indoor views on 88F and 89F and check for reopening.
w126730|Closed through 29 Dec|https://ncm.ddm.org.tw/xmnews/cont?xsmsid=0K316647902783935953&sid=0Q292331017381136191|The whole monastery is closed to visitors from 25 through 29 December 2026 for a retreat.
w126704|Repairs through 13 Apr|https://afrc.mnd.gov.tw/faith_martyr/news.aspx?sn=31597|The shrine may change visitor routes and guard ceremonies during roof repairs through 13 April 2027. Follow the signs on arrival.
w953|Collection on rotation|{g[236]}|The December guide places the Jadeite Cabbage in Chiayi through 7 March 2027. Confirm its return before making a special trip.
w946|Main hall works|{g[53]}|The Maokong guide reports Lingxiao Palace closed for repairs. Confirm access if the palace is the main reason for your stop.
w467138|Check viewpoint access|{g[67]}|Renovations may restrict the main viewing platforms. Make time for the temple itself.
w79342|Museum under repair|{g[242]}|Walk the park and see the Hot Spring Museum exterior. Repairs are expected through October 2027. Beitou Museum on Youya Road is a separate visit.""")

a.present(f"""w82849|A|12|Jingmei Night Market|景美夜市|Neighbourhood food lanes|A daytime market for household goods turns into a busy supper stop for students and neighbours at the foot of Xianjiyan.|Start where Jingmei Street meets Lane 103, Jingwen Street. Look north for pan-fried buns, then return past the braised snacks to the tofu pudding stalls.|-|Two independent writers and a second review establish a real south-side market itinerary with everyday shopping and a food walk. It pairs naturally with the ridge.
w126737|S|21|Zhishan Garden|至善園|Classical garden|A scholar’s garden beside the National Palace Museum links the Brush Washing Pond with a waterside pavilion at the Jade Bridge.|Walk the circuit to the Orchid Pavilion while there is daylight. The garden keeps its own hours and normally closes on Mondays.|https://www.taipeitravelgeek.com/shilin-walking-cycling-route|This is a separate garden visit with independent ratings. Two guides and mapped structures support a public circuit with a clear visual theme beyond the museum galleries.
w4936732|F|12|Bandao Beef Noodle|半島牛肉麵|Beef noodle soup|Generous chunks of beef fill the bowl at this little noodle shop in a side lane near Taipei City Hall.|Order the beef noodle soup at 23 Lane 215, Zhongxiao East Road Section 5. Find the 半島牛肉麵 sign just south of the avenue.|-|A specific beef noodle guide and a second check of the shop location support a hearty beef-focused bowl in Xinyi. Niu Dian in Ximen remains the place to compare broths.""")
a.legs2("""The Jingmei ridge and market|Climb from the arch on Lane 243 of Jingxing Road to the summit rock while it is light. Come down the same way and walk west towards Jingmei Station. Finish with buns and a bowl of tofu pudding on the market lanes.|w5659732 w82849
From carved jade to garden ponds|Choose two galleries in the National Palace Museum. Take the path down towards the garden beside the entrance and look for the pavilion at the Jade Bridge. Allow time for its earlier closing and check Monday access.|w953 w126737""")

