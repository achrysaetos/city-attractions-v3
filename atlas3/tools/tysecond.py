from siteedit import *
a=Edition('ty')
a.discovery([r for r in rows('independent/japan/ty.discovery.tsv')if r[-1]!='t25467182'and len(r)==6 and all(k in a.d for k in r[-1].split())])
a.discovery([['S','Asakusa Shrine halls','https://asakusajinja.jp/asakusajinja/about/','2026-12-27','The connected shrine halls of 1649 survived the destruction of the surrounding area. Look for the mythical animals painted on the woodwork.','w19910'],
['S','Edo-Tokyo Museum winter closure','https://www.edo-tokyo-museum.or.jp/news/news-new-year-2026-2027.html','2026-12-27','The museum closes from 25 December 2026 through New Year’s Day. Its permanent galleries have free entry on 2 and 3 January 2027.','w958']])
a.put('join','w79533|t1566507','w79988|t1987344')
a.put('types','w3745569|A')
a.present("""w3745569|A|21|Green Springs, Tachikawa|GREEN SPRINGS 立川|Public art and terraces|A water staircase recalls the old airfield runway in this open district of planted walks, art and performance spaces beside Showa Kinen Park.|From Tachikawa-Kita follow the crossing paths, climb the cascade steps to the view over the park and look for the weather-responsive TANE lights after dusk.|https://greensprings.jp/about/|The stepped public route, former runway and outdoor art programme are the draw. The campus has its own rating and qualifies as an Area.
w19910|S|21|Asakusa Shrine|浅草神社|Edo shrine buildings|The connected halls dedicated to Asakusa’s three founders survive from 1649, a rare chance to see the original painted timberwork near Sensoji.|Turn northeast from the temple courtyard and look for the phoenix and winged dragon on the shrine. Give worshippers space, particularly in the May festival season.|https://asakusajinja.jp/asakusajinja/about/|The connected halls have a year-round draw independent of the festival and a separate history and audience from Sensoji.""")
for k,why in [
 ('d21254153','The operator lists this branch from October 2026. The scope of the large single-platform count is unclear. Selling familiar luxury brands provides too little extra reason to make the trip.'),
 ('d6574464','A useful option for groups seeking halal and vegan dishes together. The burgers themselves are not distinctive enough to justify a separate stop.'),
 ('d9175996','Spicy fried chicken adds crunch. The broth comparison at Thank and halal wagyu ramen in Shibuya offer stronger reasons to seek out a particular counter.'),
 ('d21691260','The chicken and fish broth is elaborate. Duck and leek in Okachimachi and the lobster ramen with risotto offer more distinctive introductions to Tokyo’s ramen counters.'),
 ('t23150678','The upstairs brewery is closed to visitors. The farm citrus in the mikan beer gives the taproom a local connection but too little additional draw for a dedicated beer trip.'),
 ('w115406','The French toast makes a fine break in Shinjuku. The rotating teas and syrup with a hotcake in Kichijoji are a more distinctive reason to plan a café visit.'),
 ('w400309','The name recalls the market carts and the espresso is unusually dark. These alone are too thin a reason for a dedicated visit compared with the roasting and brewing experiences elsewhere.'),
 ('d13500172','The operator describes a miniature robot battle. We could not confirm current dates at the specific Taihei address independently of a single directory listing.')]:
 a.drop(k,why)
save('staging/ty.part.tsv',[r for r in rows('staging/ty.part.tsv')if r[1]!='w19910'])
a.features('t320511|w79988|Wako clock tower|和光本館 時計塔')
a.remarks("""d15747771|Ask for a freshly fried age-manju with tea or chilled sweet bean soup in summer. Check for closures on Sundays, Mondays and public holidays.
w2670120|Plan a lunch near Nishi-Hachioji Station if you’re heading west. Avoid Sundays and public holidays. Ask for extra onion for more crunch.
w2670079|Call early to reserve the eel by size and ask separately for a seat. You can still have a wait. Check holiday closures before going to Komiya.
w370249|Book the main shop on the tenth floor at 1-10-2 Nishi-Shinjuku. Check the group size for all three cooking styles and agree on a single plan for the table.
w6687434|Find the Ice Cubes building at 1-8-10 Jingumae. Check appointment requirements for the third-floor Custom Shop and ask before trying a guitar.
w1251745|Bring a clean pressure-rated growler or buy one here. The special filler works with the shop’s own glass model. Keep the beer cold and drink within three days.""","A second check identified practical limits on timing, equipment or advance reservations.")
a.edit('w428646','The Kanda directory identifies the present counter, separate from the earlier premises.',why='The kitchen at this Jimbocho favourite sends out a crisp pork cutlet on rice under a pool of almost black curry.')
a.edit('w370272','Checked the updated floor directory and the craft sections.',why='Timber, craft materials and tools share the upper floors of the Takashimaya Times Square complex, with a workshop for wood projects and a knife sharpening counter.',tip='Approach from the station’s New South side. Head for the knife counter on seven and work down to the workshop and craft materials on six.')
a.permits("""w958|Museum holiday|https://www.edo-tokyo-museum.or.jp/news/news-new-year-2026-2027.html|Closed 25 December 2026 to 1 January 2027. Entry to the permanent galleries is free on 2 and 3 January. The special exhibition requires a ticket.
w1251745|Winter break|https://www.craftbeers.tokyo/tap-growler-shimokitazawa|Check the 4 to 11 January 2027 break before travelling.
w370272|New Year closure|-|The Shinjuku shop is due to close on 1 and 2 January 2027.""")
a.put('walks',['Tsukiji from coffee to tuna'])
a.legs2("""The route of the lanterns|Ride the lift across from Kaminarimon for a view down the temple approach. Pass under the lantern, follow Nakamise to Hozomon and climb to the main hall of Sensoji. Look for the 1649 shrine to the northeast, then head north for two shades of matcha gelato.|w116962 w36751 w970 w19910 w381236
Beyond the tuna counter|Look closely at the stonework of Tsukiji Hongwanji. Cross into the outer market for a bluefin bowl at Seagen and continue past the kitchen stalls. Walk to the southeast edge to see the food memorials at Namiyoke Shrine.|d5373550 w480326 w2335290 w126940
Sketching Shinjuku|Take a morning circuit of the ponds and tree avenues at Shinjuku Gyoen. Leave by Shinjuku Gate for the pen displays at Sekaido. Look for the patterned facade of Isetan before heading downstairs to the food counters.|w956 w459307 w79525
From the ice to the airfield|Begin at the Polar Science Museum on a day it opens to the public. Walk south toward the terraces of Green Springs. Trace the line of the old airfield in the cascade steps and look out over Showa Kinen Park.|w186706 w3745569
Western Shinjuku skyline|Choose an early afternoon exhibition at Sompo before heading west to the Peace Memorial Museum high in the Sumitomo Building. Ride the city hall lifts for a free view and return to Citizens’ Plaza to see the building become a screen. Check the last entries.|w116974 w127096 t12879871 t28658549""")
a.put('walks',['Nishi-Shinjuku after four'])

