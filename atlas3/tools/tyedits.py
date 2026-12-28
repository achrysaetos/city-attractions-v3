from siteedit import *
from jalanreview import records
a=Edition('ty')
a.discovery([r for r in rows('independent/japan/ty.discovery.tsv')if r[5]!='t25467182'])
a.discovery([
 ['S','Koami Shrine buildings and coin washing','https://www.koamijinja.or.jp/precinct/','2026-12-27','The surviving shrine buildings date to 1929. They include a five-sided kagura hall, carved rising and descending dragons and a coin-washing well on the left.','w116950'],
 ['F','Gransta Tokyo concourses','https://www.gransta.jp/gr_cswp/wp-content/uploads/2026/12/2026-2027_gstokyo-marunouchi_1216n.pdf','2026-12-27','Gransta lists T’s Tantan on B1 outside the ticket gates in Square Zero and Kindai Fisheries on 1F inside the gates in Central Passage.','d9224361 w369798']
])
a.put('join','w117122|t1568849','w437338|t7318005')
j=records('ty')
a.append([dict(j[x],joint=k,lat=None,lon=None,addr='') for x,k in [('j1373350594','w481891'),('j1670627869','t561722')]])
a.present("""w117122|S|21|Rikkyo University, Ikebukuro|立教大学 池袋キャンパス|Red-brick campus|A path through the main gate frames the ivy-covered arches and clock tower of Morris Hall, with a brick chapel just to one side.|Follow the public path to the chapel and old dining hall. Groups under ten can usually explore outside without booking. Avoid exam closures and keep people out of photos.|https://www.rikkyo.ac.jp/admissions/visit/tours/visit01.html|The two listings describe the same Ikebukuro campus. Together they clear the agreement rule. The university confirms independent access to the historic exteriors.
w126877|S|21|Tokyo Daijingu|東京大神宮|Shinto wedding traditions|Founded in 1880 to bring worship of the Ise deities to Tokyo, this shrine helped establish the Shinto wedding ceremony and draws people praying for a good match.|Walk over from Iidabashi and look for the votive tablets. Give wedding parties space and expect queues around New Year.|https://www.tokyodaijingu.or.jp/english/index_e.html|The link between the development of the wedding rite and matchmaking prayers today gives the small site a specialist draw independent of its garden.
w116950|S|21|Koami Shrine|小網神社|Carved shrine and coin well|Two dragons climb and descend the carved wooden porch of this 1929 shrine in Nihonbashi, beside a rare five-sided kagura hall.|Look to the left of the shrine for the well where worshippers wash money to keep in their wallets. Allow extra time if there is a line.|https://www.koamijinja.or.jp/precinct/|The surviving prewar timber shrine and five-sided kagura hall make a case for a visit even for someone who skips the coin ritual.""")
a.drop('j1339985299','This rating covers the wheel class. The more distinctive one-visit lacquer repair class runs at another address. Firing and shipping a bowl here add time and cost to a widely available activity.')
a.drop('t28137341','One can take a patterned ring home quickly in Asakusa. The Sangenjaya workshop offers a stronger reason to devote time to a ring, with joining and shaping as well as a surface finish.')
a.more("""t321129|n1033263096|浅草すしや通り・食通街の交差点|Start at Sushiya Street and Shokutsugai to walk the entertainment quarter west of Sensoji.
t320525|n3349902309|お台場海浜公園駅から海辺へ|Odaiba-kaihinkoen Station is the eastern approach to the beach walk.
c10558901|n597685675|渋谷駅 ハチ公口前・忠犬ハチ公像|The statue is the meeting point before the crossing and the walk up Koen-dori.
t610350|n3790205545|神宮前交差点・表参道と明治通り|The boulevard walk begins at the Jingumae intersection.
t610349|w139043792|神宮前5丁目 GYRE横・キャットストリート入口|Enter the lane beside GYRE, south of Omotesando.
t1200230|n2217212323|下北沢駅|The vintage shops and the rail corridor are easiest to find from Shimokitazawa Station.
t1058190|n253889488|神楽坂下交差点・外堀通り|Base of the slope across from Iidabashi.
t1022216|w1367250759|谷中7丁目 天王寺前|The quiet temple walk begins by Tennoji, away from the steps to the shopping street.
w115525|n380539274|西日暮里3丁目 夕やけだんだんから谷中銀座へ|The shopping street begins below Yuyake Dandan.
w126857|n3977637302|中目黒駅 正面改札から目黒川へ|Walk from the main ticket gate at Nakameguro Station to the river before heading upstream.
w79976|n13385682801|西浅草1丁目 ニイミ洋食器店前|The giant chef marks the southern entrance to Kappabashi.
c10572510|w90839642|秋葉原駅 電気街口・秋葉原ラジオセンター|Start at Radio Center outside Akihabara Station.
w186462|w732031435|国営昭和記念公園 西立川口|The west Tachikawa gate is next to Nishi-Tachikawa Station.
w186480|w1283284774|京王よみうりランド駅前 スカイシャトル京王口ステイション|Start here for the gondola up to the park at 4015-1 Yanokuchi, Inagi.
w36795|n7108869687|豊洲市場6街区 水産仲卸売場棟3階 寿司大|The restaurant is in the elevated dining area of Building 6.
w117122|w155112062|豊島区西池袋3丁目34-1 立教大学 本館|Morris Hall just beyond the main gate is the focus of the exterior walk.""")
a.start('w79432','n6003241794','Takaosanguchi Station · 高尾山口駅','Trail access')
a.remarks("""w186462|Enter at the gate by Nishi-Tachikawa Station. Check for seasonal closures, then choose a bike for the cycle circuit or walk to the Japanese garden.
w186480|The pin is the lower Sky Shuttle station. Check gondola service before riding up from Keio Yomiuriland Station and reserve a time for the noodle workshop.
w36795|Go to the third floor of Building 6 on a trading day. Even a dawn arrival can mean a long wait, so have a second breakfast option in mind.
w79432|Start at Takaosanguchi Station and take Trail 1 past Yakuoin. Check the visitor centre’s latest trail and summit restrictions before setting off.
w3065125|Allow an island stay. From Hachijojima Airport take a 25-minute drive or plan around the bus to Sueyoshi Onsen-mae. Bring cash and a towel. Usually closed Tuesdays.
w1014260|Book the Japanese tour and take the shuttle from Bubaigawara. Under-20s need an adult. Drivers and cyclists must skip the beer.
j201402463|Reserve for primary school age and up. Primary pupils need an adult. Take a local monorail to Shin-Seibijo, one stop beyond the similarly named Seibijo on the way from central Tokyo.
d9224361|Find Central Passage on Gransta Tokyo’s first floor inside the JR ticket gates. Ask for the all-tuna teoke sushi to compare lean, medium-fat and fatty cuts.
w369798|Look for Square Zero on B1 outside the JR ticket gates. Allow time to exit if you are changing trains.""","Checked which entrance to use and how to plan around current access conditions.")
a.edit('j201402463','Use the precise stop. Seibijo and Shin-Seibijo are different stations on the same line.',tip='Reserve for primary school age and up. Primary pupils need an adult. Take a local monorail to Shin-Seibijo, checking the full station name before getting off.')
a.permits("""w186462|Park closures|-|The park lists 31 December, 1 January and 18 to 22 January 2027 as closed. Check the new seasonal Tuesday rules from February 2027.
w186480|Winter lights|-|The 2026–27 season runs through 4 April 2027. Check evening openings for your visit.
w36795|Market holidays|https://www.shijou.metro.tokyo.lg.jp/documents/d/shijou/r9suisan-csv|The market closes from 31 December 2026 through 4 January 2027. The restaurant may also close independently.
w79432|Summit works|-|Part of the approach from Trail 5 and the immediate lookout area are scheduled to close from 5 January through 31 March 2027. Check the route before heading up.
w117122|Entrance exams|-|The university excludes 5 to 13 February from the regular self-guided visiting schedule. Check for other campus closures.""")
a.put('prior','w118621|t12879871|The city hall visit covers both towers. The north deck is included there without transferring its separate reviews.','w126857|w126857|The cherry walk has its own evidence, separate from the river as a whole. The new pin starts at Nakameguro.','d21331102|d21331102|Same Shiba restaurant.','d2913628|d2913628|Same Kabukicho show bar.','c33520802|c33520802|Same Asakusa water bus offering.','d3317200|d3317200|Same Jimbocho curry restaurant.')
a.features("""w970|w19910|Asakusa Shrine|浅草神社
t320525|w394752|Odaiba Marine Park|お台場海浜公園
t320525|-|Rainbow Bridge view|レインボーブリッジ
c10558901|w36740|Hachiko Statue|忠犬ハチ公像
t1022216|w127000|Tennoji Temple|天王寺
w115525|w127088|Sunset Steps|夕やけだんだん
t12879871|w118621|North Observation Deck|北展望室
w13558044|w1318131|Chidorigafuchi Moat|千鳥ヶ淵""")

