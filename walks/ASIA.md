# Walking in the 12 Asian cities

[Walks in the app](../docs/APP.md#walks) · [How the planner works](README.md) · [Add another city](../ADDING-WALKS.md)

Start with a good street. The best part of a walk might begin halfway along a river, around a market corner or on a staircase above the main road. Joining two excellent blocks with an ordinary crossing can be worth more than staying on one famous street. On other trips the shortest route is already the walk to take.

The 11 additions to [Shanghai](README.md) contribute **791 walks**, **655 shorter passages** and **1,925 source records**. Each city has a separate map, a collection of complete walks and a planner that can use part of any walk in either direction. We kept the place selections unchanged.

## Where the streets came from

1. **Look for walks before fitting the pins.** Search the existing multilingual archive for itineraries, streets, neighborhood accounts, parks, markets and local walking guides. The first search produced 4,853 candidate records. Screen by relevance, origin and specificity. A local walking account can locate a useful turn. A park authority or operator is a better source for gates and hours. Several pages from one publisher still represent one editorial family.
2. **Search the map separately.** The street inventory surfaced 31,572 leads, including named streets and clusters of unnamed paths. Look at continuity, public transport, watersides, footbridges and concentrations of local life. Review low-density paths too. These figures describe the initial search. Only a subset of the articles and streets received a close reading.
3. **Compare pedestrian routes.** Trace each chosen line over actual mapped edges. Compare the closest street, the opposite bank and tempting shortcuts. Grade specific stretches and write a reason to look around. Keep the ordinary links plain. Add the place approaches and check the distance on foot. Avoid joining a pier to the shore across the water, or a bridge deck to the road below.
4. **Try to break the result.** In ten cities we held 52 of the guide candidates back for a second look. Beijing used a repeat review of gaps after testing its first collection. Check omitted districts, long diversions, suspiciously short crossings, stops without a nearby walk and routes that offer no highlight. The city notes below record decisions that changed the map and places where we drew the line.

Follow the code in the table to find the ordered street nodes, leg descriptions, grades, alternate approaches, local access rules and source IDs. The app links to the publications. The 11 new books include a family label and URL for each source. Each complete walk in those books cites at least two families. Some evidence is an excerpt, a locator or a map. A reference supports the choice of place or street and may cover only part of a walk. It does not certify every turn.

**These are desk-reviewed plans.** We have not field-tested the walks. The [map editions](README.md#other-cities) date from December 2026. Check recent works, closures, market hours, ferries, heat and trail conditions locally. A road centerline does not tell you that there is a pavement, safe crossing or step-free route. An estimate begins at the mapped approach. Allow time to reach it from the actual door.

## Try one trip in each city

Open **Walks → Browse walks → Plan a walk** and choose the two places in order. Leave the budget at 45 minutes with no stops. Compare the **shortest** mapped route with the **suggested** route. Both times below are minutes on foot. The planner also sets aside time for crossings. Add time for the last few metres to a door, queues and visits.

| City | Start → finish | Shortest | Suggested | What to look for |
| --- | --- | ---: | ---: | --- |
| Shanghai | Fuxing Park → Tianzifang | 22 | 24 | Compare the big courtyards on Sinan Road with the narrow entrances near Taikang Road. |
| Beijing | Qianmen Street → Liulichang Cultural Street | 22 | 23 | Follow the change from cloth shoes on Dashilar to studios on Yangmeizhu and calligraphy brushes on Liulichang. |
| Kyoto | Kamo River → Demachi Futaba | 37 | 38 | Stay with the weirs and grass banks nearly to the confectioner’s door. Allow for the queue. |
| Osaka | Dotonbori → Yaekatsu | 36 | 38 | Pass the towers of cookware in Doguyasuji, the hobby shops on Ota Road and the real tower at Shinsekai. |
| Tokyo | Asakusa → Tokyo Skytree | 29 | 35 | Take in the signs over Denboin-dori and the snack shops on Nakamise before crossing the Sumida at Azuma Bridge. |
| Guangzhou | Lychee Bay → Nanxin Milk Desserts | 22 | 25 | From the canal steps, see the backs of the arcades and come out by the opera guild on Enning Road. |
| Shenzhen | Shenzhen Bay Park promenade → Mangrove Coastal Ecological Park | 10 | 10 | Stay on the waterfront looking across to Hong Kong. All 640 m of the shortest path already earn their place. |
| Hong Kong | Star Ferry → Kai Kai Dessert, Jordan | 26 | 29 | Start on the Kowloon side. Listen for the shift from Canton Road traffic to the birds in Kowloon Park. |
| Taipei | Dihua Street → The Red House | 23 | 27 | Look above the market awnings, then compare the buildings around the North Gate with the theaters of Ximending. |
| Singapore | Chinatown → Lau Pa Sat | 12 | 16 | Take Mohamed Ali Lane past the murals, climb Ann Siang Hill and come down to the temples on the old shoreline. |
| Seoul | Gwangjang Market → Dongdaemun Design Plaza | 18 | 23 | The food stalls give way to chicken restaurants and then to rolls of fabric on the approach to the East Gate. |
| Bangkok | Talat Noi → Prachak Roast Duck | 25 | 26 | Look up at the Garuda figures on the old post office before the street narrows back to individual shopfronts. |

These examples illustrate the tradeoffs. In Kyoto the extra minute changes a route with about 310 m of highlighted walking into one with almost 2.6 km. In Shenzhen a detour would take you away from the main attraction. The audit below includes the less rewarding journeys too.

![In Hong Kong the planner suggests 29 minutes through Kowloon Park from the Star Ferry to Kai Kai Dessert. The shortest route takes 26 minutes.](../docs/screenshots/hong-kong-walks.jpg)

## Where a traveler can start

The **860 walks** include 184 circuits. The graded streets total about 1,127 km. Each stretch counts once per city even when several walks use it. Passages let the planner change streets or continue beyond a featured walk. Only 341 of 723 passages receive credit for something to see.

| City | Book | Walks | Circuits | Passages | Graded km | Sources | Approaches / places | Ideas in 45 min |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Shanghai](README.md#what-the-shanghai-audit-found) | [`sh`](shanghai.py) | 69 | 10 | 68 | 105.0 | 183 | 165 / 183 | 158 |
| [Beijing](#beijing) | [`bj`](books/bj.json) | 73 | 15 | 59 | 95.3 | 164 | 107 / 131 | 101 |
| [Kyoto](#kyoto) | [`ky`](books/ky.json) | 58 | 11 | 37 | 64.2 | 154 | 163 / 166 | 143 |
| [Osaka](#osaka) | [`os`](books/os.json) | 44 | 15 | 45 | 51.7 | 134 | 124 / 126 | 122 |
| [Tokyo](#tokyo) | [`ty`](books/ty.json) | 110 | 17 | 115 | 136.3 | 312 | 215 / 220 | 210 |
| [Guangzhou](#guangzhou) | [`gz`](books/gz.json) | 47 | 12 | 53 | 70.0 | 115 | 67 / 85 | 64 |
| [Shenzhen](#shenzhen) | [`sz`](books/sz.json) | 60 | 15 | 36 | 87.8 | 137 | 79 / 90 | 70 |
| [Hong Kong](#hong-kong) | [`hk`](books/hk.json) | 72 | 13 | 64 | 92.4 | 129 | 160 / 176 | 151 |
| [Taipei](#taipei) | [`tw`](books/tw.json) | 88 | 17 | 83 | 100.2 | 170 | 166 / 168 | 162 |
| [Singapore](#singapore) | [`sg`](books/sg.json) | 73 | 17 | 43 | 112.6 | 180 | 198 / 203 | 177 |
| [Seoul](#seoul) | [`se`](books/se.json) | 83 | 19 | 67 | 113.9 | 203 | 159 / 161 | 146 |
| [Bangkok](#bangkok) | [`bk`](books/bk.json) | 83 | 23 | 53 | 97.2 | 227 | 150 / 160 | 137 |
| **Total** |  | 860 | 184 | 723 | 1,126.6 | 2,108 | 1,753 / 1,869 | 1,641 |

An **approach** is a nearby mapped point where a walk can start or end. An **idea** means the planner can suggest a worthwhile walk starting there within 45 minutes, including a crossing allowance and no visit time. We also tested arrivals. 511 starting points offer a circuit home. 112 places with an approach lack a qualifying 45-minute idea and 116 have no usable approach. Named starts without an atlas pin are still available. These figures measure convenience for atlas users. They cannot measure the fraction of a city’s good streets discovered.

The app offers **Plan a walk here** only where a place has a usable approach. Nineteen of the other places point to a separate walk. For example, the Forbidden City card opens the view from the moat and the Qixing Mountain card offers a short volcanic landscape walk from Xiaoyoukeng. Neither shortcut leads through a palace checkpoint or up to the summit. The remaining 97 cards keep their usual directions. A place with a mapped approach can also have a separate **Nearby · starts at** card, for example a route inside Taipei Zoo. The app keeps that walk separate from timed suggestions starting at the street.

## What changes between two fixed points?

We tested 69,078 unordered pairs of mapped approaches up to 5 km apart as the crow flies. 63,203 had a distinct, connected route within the planner’s diversion limits. The remainder included 5,771 on separate networks, 31 sharing a start and 73 with an excessive diversion or missing link. Separate components can mean an island or paid garden. They can also mean a missing public connection. We tried 20, 30, 45, 60 and 90 minutes on every connected pair.

Allow less time and two things change. Fewer pairs fit and the shortest route wins more often among those that do. These tests include crossing time and no stops. A different route can be faster, for instance when it avoids stairs.

| Time available | Too far on foot | Fit | Shortest chosen | Different route chosen |
| --- | ---: | ---: | ---: | ---: |
| 20 min | 55,317 | 7,886 | 3,227 | 4,659 |
| 30 min | 48,588 | 14,615 | 4,115 | 10,500 |
| 45 min | 37,694 | 25,509 | 4,536 | 20,973 |
| 60 min | 26,257 | 36,946 | 4,908 | 32,038 |
| 90 min | 6,882 | 56,321 | 5,066 | 51,255 |

The figures hold the default approaches fixed. The app offered a different entrance or approach for 607 of the nearby pairs. In Hong Kong alone, 2,604 pairs were on separate networks. A ferry can make two good walks into one outing, but the planner stops at the pier. In Shenzhen there were just 127 trips that fit 45 minutes. A walk along the coast can be worthwhile even if it connects few pins.

At **45 minutes**, how much of a walk runs along streets we would point out to a friend? The two percentages show the average share of each trip’s distance on those stretches. Extra time is the mean over all trips that fit, including the ones that stayed direct. **Joined** counts trips drawing on more than one featured walk or passage. **Plain** counts trips without a credited stretch.

| City | Pairs tested | Fit 45 min | Shortest | Recommended | Extra min | Joined | Plain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Shanghai](README.md#what-the-shanghai-audit-found) | 7,970 | 2,663 | 33.4% | 61.3% | 2.77 | 2,091 | 79 |
| [Beijing](#beijing) | 1,879 | 415 | 35.4% | 59.6% | 1.58 | 264 | 27 |
| [Kyoto](#kyoto) | 7,698 | 3,468 | 15.2% | 54.2% | 3.40 | 2,433 | 316 |
| [Osaka](#osaka) | 6,122 | 2,801 | 20.5% | 58.6% | 3.14 | 2,170 | 177 |
| [Tokyo](#tokyo) | 8,556 | 2,442 | 18.7% | 56.1% | 2.99 | 1,741 | 122 |
| [Guangzhou](#guangzhou) | 1,151 | 482 | 34.9% | 62.5% | 2.64 | 378 | 4 |
| [Shenzhen](#shenzhen) | 472 | 127 | 32.1% | 43.4% | 1.38 | 48 | 14 |
| [Hong Kong](#hong-kong) | 6,435 | 2,183 | 14.8% | 55.0% | 3.24 | 1,363 | 209 |
| [Taipei](#taipei) | 7,610 | 2,804 | 16.9% | 58.9% | 3.94 | 2,288 | 80 |
| [Singapore](#singapore) | 9,007 | 4,047 | 22.9% | 57.6% | 4.07 | 3,246 | 155 |
| [Seoul](#seoul) | 5,494 | 2,260 | 26.6% | 64.9% | 3.74 | 1,835 | 66 |
| [Bangkok](#bangkok) | 6,684 | 1,817 | 30.3% | 67.8% | 3.44 | 1,464 | 60 |
| **Total** | 69,078 | 25,509 | 22.3% | 58.8% | 3.40 | 19,321 | 1,309 |

Across 25,509 qualifying trips, about 22% of the average shortest walk was on highlighted streets, rising to about 59% for the recommendation. The mean change was about 3.4 walking minutes. 1,439 trips added ten minutes or more. The audit uses the same grades to select and evaluate the walks. It shows that the planner uses the material, but it cannot tell us how much a traveler will enjoy it.

Run `node walks/check.js ky --audit` from the repository root for Kyoto. Substitute another code for its book. Add `--details` to print individual gaps and write a local pairs file. See [rebuild instructions](README.md#rebuild-the-walking-network) for the matching maps and compilers. The [Shanghai review](README.md#did-the-routes-improve) also compares two earlier editions using fixed street descriptions.

## Did the extra walks improve routes?

The last review expanded six cities from a starting collection of 744 walks across Asia. One question mattered most. If you already had two places and 45 minutes, would you actually walk down better streets? Simply labeling a lovely street you already used could make the numbers look better.

We saved the recommended paths for 8,919 feasible pairs in the six cities. We could compare **8,754** at the same mapped endpoints, with the same walking budget. We excluded 125 with a changed approach, 11 with an unavailable endpoint and 29 where we could not identify the former path unambiguously on the new map. Each retained path had to follow the same connected sequence of coordinates and distances as before. We ignored a change in how shared cycle paths are labeled, which affects neither access nor walking time.

**Original** is the mean share of each earlier walk on highlighted streets using the earlier descriptions. **Rescored** gives those exact paths credit for every stretch recognized later. Compare **Rescored** with **Now** to see the benefit of taking a different route. Both use the current grades. The last three columns compare average walking time and the number of trips that gained or lost at least 100 m of highlighted walking.

| City | Comparable trips | Original | Rescored | Now | Time change | Gained 100 m | Lost 100 m |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shanghai | 2,595 | 55.3% | 59.0% | 61.7% | +6.5 s | 398 | 68 |
| Beijing | 387 | 57.5% | 59.2% | 60.9% | +0.2 s | 31 | 3 |
| Tokyo | 2,392 | 43.5% | 48.8% | 56.4% | +26.0 s | 640 | 50 |
| Guangzhou | 480 | 59.4% | 61.5% | 62.5% | +3.2 s | 44 | 4 |
| Shenzhen | 121 | 35.5% | 41.4% | 44.1% | +11.4 s | 13 | 2 |
| Taipei | 2,779 | 46.2% | 50.3% | 58.9% | +20.7 s | 1,024 | 135 |
| **All six** | 8,754 | 49.2% | 53.3% | 59.1% | +15.9 s | 2,150 | 262 |

The line changed on 2,834 trips. Among the 262 that lost at least 100 m, 239 got faster, 22 took the same time and one took longer. On that last trip, from Pon Ding to Hanko 60 in Taipei, the recommendation added a minute and lost 168 m of highlighted walking. Its longest continuous stretch grew from 914 m to 1,146 m. In Shanghai, the walk from Guang Ming Cun to the Yunzhou weekend market lost 194 m and spent more time on a main road for no time saving. The planner can miss a stronger choice.

A different measure of coverage is whether you can start with just one place. Across all 12 cities, the number of places with a 45-minute idea rose from 1,550 to 1,641. This includes new starts that a test of existing trips would miss. A nearby walk starting at a different gate does not count. These comparisons measure the use of streets we selected. Enjoyment, conditions and ease of access still need checking in person.

## How much do the short passages change a walk?

We tried 100 trips in each city twice. Once the planner knew only the complete walks. Then it had the shorter passages too. All mapped streets remained walkable under the same access rules, with the same endpoints, speeds and 45-minute budget. Each city counts equally in this sample. In the full audit above, cities with more nearby pairs contribute more trips.

The important comparison is between the last two rows. A route can pass an excellent block by chance, even when the planner has no description of it.

| Route chosen with | Streets counted with | Average share on highlighted streets |
| --- | --- | ---: |
| Complete walks | Complete walks | 51.6% |
| Complete walks | Full collection | 54.2% |
| Full collection | Full collection | 56.9% |

The route changed on **293 of 1,200 trips**. On the trips that changed, the longest continuous highlighted stretch grew by about 210 m on average, for about 43 seconds of extra walking. Across the full sample the averages were 51 m and ten seconds.

- **A better connection.** From Ginza to the main Nihonbashi Mitsukoshi store in Tokyo, both choices take 29 minutes. Using Kyobashi links the two halves into one continuous 1.86 km stretch. The earlier route had 916 m of highlighted walking.
- **A tradeoff.** From Sanjusangendo to Saryo Tsujiri in Gion, the 30-minute route follows Yamato-oji and cuts across to the red lattices of Hanamikoji. It saves eight minutes and loses about 820 m of highlighted walking compared with the earlier route along the Kamo. Someone who wants the river can set an intermediate stop on the bank.
- **A miss.** From the Blue House area of Wan Chai to Fook Lam Moon, the new recommendation takes one minute longer and covers about 80 m less highlighted street. Across the sample, 203 trips gained at least 100 m and 27 lost at least 100 m. The search keeps a limited set of routes and can overlook a better one.

Run `node walks/check.js ty --compare-passages` to repeat the Tokyo sample. The check sorts pairs by a hash of the two place IDs and takes the first 100 eligible within the budget. Add `--details` to see which trips changed. This measures the effect of using the passages in the planner. The same editors still decide which streets to highlight.

## Beijing

The lake shore and the hutongs have to work both together and apart. On the first pass the approaches to Yinding Bridge dropped out with an unnamed road filter. Checking the lanes against the map recovered the actual bridge. From its southern foot the east end of Yandai is about 260 m away, avoiding an implausible trip around the lake.

| Area | Decision on foot |
| --- | --- |
| Shichahai, Gulou and Yonghegong | Keep both banks, the turn through Ya’er, Mao’er, the timekeepers’ square, Fangjia and the Guozijian circuit. Turn into a residential lane only where the mapped public way continues. |
| Qianmen, Dashilar and Xisi | Compare the tram street, Yangmeizhu and Liulichang with the faster route across the blocks. At Xisi, offset the turn to Baitasi with an ordinary crossing. Treat the pagoda and the numbered lanes as the reward. |
| Imperial City, Dongsi and the Legation Quarter | Use the outside moat. Keep Tiananmen and the one-way palace visit out of the through network. No invented climb to Jingshan’s central pavilion. Keep west and east Jiaomin separate across the security zone. |
| Beixinqiao, Dengshikou and Chongwenmen | The first routing audit showed repeated plain trips. Review of the local cultural routes and walking accounts led to three additions around Jiudaowan, Lao She’s lane and the Ming wall. The long connection north to the observatory earns no scenic credit until the final approach. |
| Parks and lake gardens | Isolate ticketed interiors. Offer street-side alternatives at Tiantan, Yuanmingyuan and Xiangshan. Keep the Summer Palace, the Old Summer Palace and the Temple of Heaven distinct. Verify steps, gates, event closures and onward travel locally. |
| Outer districts | Keep the industrial scale at 798 and Shougang, the lower Liangma path, Yuyuantan, Olympic Green, Lugou and the Sacred Way. Leave remote restaurants as individual destinations. Use separate plans for resort visits. |
| Great Wall and Gubei | Start at the actual wall access point. Badaling’s north and south climbs leave the pass in opposite directions. At Mutianyu compare the walk between lift stations with the steeper towers. Keep the admission, lift, return journey and transfers separate. The walk on Gubei’s island bridges does not provide access to the Simatai wall. |
| Muxidi | Follow the bend of the water from the Capital Museum. Use White Cloud Temple’s south-facing gate even though the west wall is closer to its pin. The planner shows the 189 m gap. |
| Ditan and Xiannongtan | Two small networks looked like gaps in the data. The gate positions, the outlines of the halls and the surviving footpaths agree. At Ditan follow the northern groves and the outside of the altar enclosure in a circuit (G555, G654, G730). Across the old city, the museum at Xiannongtan has a short outdoor walk from the northeast entrance past the Worship Hall to the Altar of Agriculture (G750, G391). Keep both visits separate from the neighboring streets. |
| Panjiayuan and Guomao | A second look beyond the old city earned two more walks. At the collectors’ market, start by the screen wall and follow the covered rows past the book section and Impression Hutong during trading hours. In Guomao, stand on the west side of the Third Ring for the CCTV towers and finish beneath the screen at The Place. Leave the traffic-heavy stretch between them ungraded. The CCTV building itself has no public approach in the planner. |

The first Beijing book had 41 walks. In the original flat-pace comparison after the extra street work, 45-minute trips without a recognized stretch fell from 66 to 50 of the same 409 feasible pairs. Mean additional walking rose from 1.32 to 1.55 minutes. This measures changes to both recognition and route selection.

## Kyoto

At Arashiyama the bamboo path first appeared to end in a dead end. The city’s note on Kameyama Park led back to the mapped park tracks and the flights of steps down to the Oi. The return along the water now closes a genuine circuit. The privately marked lane north of Jojakko-ji stays closed to the planner.

| Area | Decision on foot |
| --- | --- |
| Higashiyama, Gion and Okazaki | Use three distinct approaches to Kiyomizu, the shopfronts and stonework on the descent, the northern antiques streets, the canals, Keage and the Philosopher’s Path. Remove uncertain side passages around Hanamikoji. Follow local photography and access signs. |
| Downtown and the Kamo | Offer both sides of Shijo, Pontocho at dusk, the river walk, the Takase, the two arcades, specialist shops on Teramachi and architecture on Sanjo. Isolate Nishiki Market and offer outside street approaches. Skip the stepping stones at Demachi. |
| Nijo, the imperial park and the northwest | A Kyoto rail guide held for review suggested looking between Nijo and Okazaki. Its cycle route led to a walk with a different middle and explicit crossings. Include Nishijin, the street of Kamishichiken, and Kinukake with uncredited traffic stretches. Give the garden paths at Ryoan-ji and the botanical gardens their own walks inside the gates. |
| Western and southern Kyoto | Keep Tenryu-ji ticketed paths separate from the bamboo grove. Go beyond the grove to Sagano and Toriimoto. Test the potter’s house approach from Sanjusangen-do against Frommer’s. Keep the Inari gates, the further climb, Tofuku-ji and the Fushimi canals as different decisions. |
| Northern hills and rural valleys | Make time for Ichijoji, Kamigamo, Ohara, the lower Takao river road and two sections of Kibune. The Kurama crossing, Daimonji and unconfirmed trail links need hiking guidance. |
| South of the station | The small inner paths at Toji were easy to miss. Use the east gate approach inside the outer courts, past the hall of Kobo Daishi to the garden ticket office. G489 and G353 describe Kobo-san on the 21st of the month. Keep a separate ticketed circuit past the halls, pagoda and Hyotan Pond (G566). Offer the south gate for a walk on the streets outside. |
| The north garden gates | A filter sent walkers from Demachi Futaba on a 3.2 km diversion to the Kyoto State Guest House approach, which the planner rejected. The [ministry map](https://www.env.go.jp/garden/content/000124723.pdf) and [public access policy](https://www.env.go.jp/garden/kyotogyoen/2_guide/guide.html) confirmed six roofed passages and four open paths into the public garden. Leave the palace gates and Nakadachiuri parking aisles out. The direct trip now takes about 875 m via Ishiyakushi Gate. The same gate opens up a walk between two sweet shops, from Demachi Futaba to Toraya at Ichijo by way of the market and the palace’s north wall. Allow time for tea and check for works near Konoe Pond. |
| Lower Daigoji | A second pass over isolated paths turned up the walk inside the Nio Gate. Pass between the Kondo and the tenth-century pagoda, then continue towards the pond. G153 and G561 distinguish the lower precinct from the mountain visit. Keep the public street outside as another starting point. |

## Osaka

Two places where the boring bit matters. At Naniwabashi a brick footpath continues beneath the deck. On checking the mapped way and its two ends, the route to the rose garden dropped from 1,011 m to 253 m. At Osaka Castle, Osaka Metro describes the approach from the history museum and Chuo Ward explains the gate courts. The explicitly pedestrian gate, its passage and the perimeter of its paved forecourt give a 1,187 m approach to the keep in place of a 1,886 m diversion.

| Area | Decision on foot |
| --- | --- |
| Minami, Namba and Horie | Compare both levels on the canal, Hozenji lanes, Kuromon, arcades, Orange Street and Den Den Town. The reserved Osaka Lucci dining guide distinguished Zaura, west of Midosuji, from Ura-Namba. Follow the former theatre block through to the present comedy theatre. Keep to streets around Triangle Park. |
| Uemachi, Shinsekai, Ikuno and the south | The Seven Slopes are worth a climb. Keep their stairs distinct from the longer shrine and park approaches. Link the Korean markets via their everyday streets. Include Kizu, a short Nagai approach and the old coastal axis at Sumiyoshi. |
| Semba, Nakanoshima and the Okawa | Retain parallel routes through the old office blocks and via Midosuji. Distinguish the museum island, park, seasonal riverbanks and views from the bridges. Do not treat the Mint’s blossom event as a public passage. |
| Castle, Kita and Tenma | Look beyond the keep to the plum trees, Kyobashi, the Etchu well and Tamatsukuri. Bring back lanes in Fukushima, the approach to Umekita and a short lap among the workshops of Nakazakicho. Tenjinbashisuji already works well directly. No bonus for diverting off it. |
| Bay, outlying parks and rail breaks | Separate Tempozan from the far shore. Use outdoor steps at the aquarium complex. Keep the old flower expo gardens at Tsurumi. Skip the uncertain internal paths at Universal Studios and the incomplete public connection along Sakishima. Noda and Tamade remain individual stops. |

## Tokyo

The station district can be a better organizing principle than a citywide continuous line. Keep the shorter walking stories independent. Use trains for the distances between them.

| Area | Decision on foot |
| --- | --- |
| Both sides of the Sumida | A loop on Sakura and Azuma bridges, the railway crossing to Mizumachi, and the sweets and shrine promenade solve different trips. Only the railway crossing carries the mapped 07:00–22:00 gate notice. Keep ordinary Azuma Bridge available. |
| Yanaka, Ueno, Kanda, Kagurazaka | Go from cemetery to galleries, electronics to railway workshops, instruments to bookshops and moat to hillside. At Tokyo National Museum a nearer road puts the visitor behind buildings. Only this pin accepts a reviewed approach up to 170 m away, on the fountain plaza. |
| Palace, Nihonbashi, Ginza and bay | Keep the outside moat, internal gardens, stone bridges, merchant streets, dining under the tracks, tidal garden, fishing village, shipyard, market deck and island promenades distinct. Show an outside alternative at Tayasu Gate. No walking link across Rainbow Bridge assumed. |
| East and north | A reserved Japanese feature on traditional sweets prompted a closer look at Kameido. The shop at the turn to Tenjin and three mapped bridges earn the walk. Include the Kiba coffee blocks, Sunamachi produce counters, Shibamata, Sugamo, and the old Nikko road. Stop above the Edogawa ferry. |
| Western districts | Keep the main avenue and the buried river path in Harajuku, the Scramble circuit, the shrine forest, the western towers and east-side night lanes. Separate ticketed Shinjuku Gyoen. Use the Meguro bank beside the shops and contrast the uphill approach via Mekiri-zaka. |
| Sendagaya and Azabu-Juban | We took another look at 298 trips that fit 45 minutes without running along a highlighted street. Seventy-three were eight minutes or shorter. There is little to gain by prolonging the minute between Shibuya and the Scramble. The National Noh Theatre, on the other hand, had no 45-minute suggestion. The [Chuo Line guide](https://chuosuki.jp/30918/) describes stopping at Hatonomori Shrine between Sendagaya and the National Stadium. Follow that idea from the theater via the shogi neighborhood, staying on the public street. The walk meets the ginkgo walk at the baseball ground. In Azabu-Juban a [shopping street](https://www.gotokyo.org/en/destinations/southern-tokyo/azabu-juban/index.html) connects the station side to a walk up into Roppongi. Give the sweet shops their own short stretch. |
| Shibuya, Daikanyama and Ebisu | Take the river and the former rail line out of Shibuya. A traveler can turn toward the bars or continue up Beer Hill to the photography museum. The route uses parts of several walks where they meet. |
| Western Tokyo | In Koganei Park, the street of relocated buildings starts inside the museum. At Tama Center follow the public approach from the station. Keep the bridges within Tama Zoological Park separate. |
| Beyond the busiest pins | Keep Kichijoji’s market and pond as two walks, the former railway in Shimokitazawa, Koenji shopping streets, the Kanda riverside, the old Tokaido and Tennozu warehouses. The final temple-to-summit path on Takao is separate from the trail system. Omit the uncertain cable station link and warn about uphill times. The reserved Tamagawa and Nishi-Oi walks fell outside the connected, reviewed routes. |

## Guangzhou

On Ersha Island, the shortest path between two points on the featured crossing offers 731 m of river or park interest. Using the park and Haixin Bridge takes the recommendation from 29 to 32 minutes and brings the highlighted stretch to 1.7 km. The museum paths on the north bank cannot be assumed to continue through controlled openings on Haixinsha.

| Area | Decision on foot |
| --- | --- |
| Pearl River east | Reconcile the permit tag for the main deck with the [bridge operator’s announcement](https://huacheng.gz-cmc.com/pages/2025/01/26/a21f615513674e8c9c15adeb60cef2d0.html). Retain hours, last entry, capacity and security checks. Keep the closed stairs out and the shared path via Guangzhou Bridge available. In the east, walk the runners’ path beneath Liede Bridge, climb to the pedestrian deck and finish by the tram. |
| Xiguan | Keep the two sides of Shamian, the herb trade, opera lanes, tea houses, jade, the old residential streets and Lychee Bay connected. A check against WildChina added the Fengyuan approach and a walk via Gaodi and Daxin to contrast the trading streets with Beijing Road and Shangxiajiu. |
| Old port and Yuexiu | Two different banks at dusk and a circuit via Renmin and Jiefang bridges. Keep the cruise pier distinct from the Beijing Road side. The tomb and Five Rams are separated by a divided road. Use the park circuit via the north slope of the tower. |
| Haizhu Lake and the Memorial Hall | The lakeside loop emerged outside the pin list. From Daiyue Bridge take the long footbridge, the path by the landing and the flower beds with a view back towards Canton Tower. Keep the wetlands entry to the east separate. In the old city, the south gate into the gardens of Sun Yat-sen Memorial Hall is tagged for pedestrians. G668 and G2076 describe the trees and forecourt. Keep West Gate 1 closed in the planner. |
| West of the trading streets | Follow the street onto Shamian by the West Bridge. Extending a highlight over ordinary approaches to a garment lane had displaced the island walk on several trips without saving time. Leaving the ends plain fixed that. |
| Water and temples | Follow Donghao Creek beneath the city roads, or the footbridges in the orchards. Keep the approaches to the sea temple and the hillside Mazu temple separate from the city walks. |
| Dongshan and Tianhe | Enter the red brick villa district by Shuqian First Street to avoid a lengthy trip to the wrong side of the junction. Distinguish the free public squares from the museum and opera house interiors. |
| Outer districts | Separate Shawan, the art museums at Bai’etan, the old port and Huangpu Village. Leave the large ticketed resorts, unmapped garden entrances and the haul between port and village out. Give Baiyun a slower pace and leave time for the return. |

## Shenzhen

Try Seafood Street at Yantianxu. One extra walking minute takes you past the restaurant tanks and along the harbor, from just over 100 m of highlighted streets on the shortest route to a kilometre. Along much of the coast, the strongest promenade is already the direct route.

| Area | Decision on foot |
| --- | --- |
| Civic axis and Futian | Keep both stair approaches to the summit of Lianhua and the actual boundaries of the forecourts. Distinguish Book City’s upper deck and its street entrance. Keep the shopping tunnel out. Let the raised bridges cross the ground routes without inventing stairs. |
| Luohu, Dafen and the north | Go through Huishi to Xiangxi and use the inner alleys at Dafen. Separate the stream at Wutong from the mountain paths and the ticketed gardens. Keep Hongqiao Park’s eastern walk. Use the lower greenway between Shangwei Art Village and Gankeng. Keep Guanlan’s market and print village separate. |
| Nanshan and the bay | Leave old Shekou by the morning market or around the fishing harbor. Break the longer coastal walk before the bikes-only bridge. Move the Bay Park meeting point off a divided road to the actual promenade. Keep the university and estuary walks on the Dasha distinct. |
| OCT Loft and the old markets | A traveler at the OCT Loft pin had less than 200 m of the walk on either side. Continue through the kitchens at LOFT53 and along Enping Street to the north district. Point out the C2 entrance for B10 Live. At Guanlan keep the trading street and the shorter Lixin Lane crossing. |
| Neighborhoods beyond the main promenades | Compare Shajing’s ancestral halls with the exhibition parks in the east of Nanshan. In Huaqiangbei the food streets bring you back to street level after the electronics district. The underpass at Haibin connects across Binhe Boulevard. Avoid it in heavy rain. |
| Luohu river | A close look at trips without a recommendation turned up the west bank of the Buji. Follow the water between the MixC and Dongmen and check the low crossing by Renmin Bridge. The shopping guides establish the contrast at either end. Mapped footways and the river outline establish the route. Leave the KK Mall underground passage out of the featured line. |
| Eastern coast | Use the public waterfront outside Chung Ying Street, the seaward path on Yanmei Road and the walking boardwalk to Dameisha. Keep off the cycle bridge. Stop at Dunzhou Point. No assumed link to the lighthouse or Xichong observatory. At Dapeng show separate approaches inside and outside the fortress gate. |

## Hong Kong

Try the Tsim Sha Tsui shore from the Star Ferry. At the same endpoints the walk by the film stars and along the promenade gives another 1.1 km of harbor views for two minutes. At Aberdeen the bridge makes sense only if you want to see both shores. End on the Ap Lei Chau promenade with the market or western stretch as an extension.

| Area | Decision on foot |
| --- | --- |
| Central, Sheung Wan and the Peak | Use stairs next to the reversible escalators. Distinguish the stone steps and design studios from the morning market and incense walk and the evening bars. Keep the Peak circuit and the climb on Hatton Road separate. |
| Island shore | Use the public side of the piers and the elevated walkways. Two vehicle gates at Quarry Bay Park broke the foot route between Hoi Yu Street and the fireboat. Confirmed the park paths and both public access tags. Kept the service roads out. |
| Nan Lian Garden | The approach joins another featured path about 31 m before the Pine Path circuit. Let the traveler join the loop here and use the same short way out. Test a walk both from and back to the garden pin. |
| Kowloon | Test the contrasting market runs in Mong Kok, Sham Shui Po and Yau Ma Tei and their cross streets. Separate the inner Walled City garden from an outside approach. No ferry is a walk across Victoria Harbour. |
| Islands and heights | Stop on the village side of a doubtful ford approach on Lamma. Respect ferry access, the tide at island sites and the posted paths on the East Dam. End the Shek O walk at the bridge approach. Keep off the mountain bike line by Dragon’s Back. |
| New Territories | A second look at the heritage trail guides earned the stretch from Wing Ning Wai towards the Tang hall. Stop outside village gates. Add the bay walk by the Tseung Kwan O crossing and the walk from the seafood neighborhood to Castle Peak Bay. |

## Taipei

- Dihua Street is strongest on the importing blocks near the fabric market, the matchmaking temple and the way to the boats (G215, G58, G500, G553). The public way through Water Gate 5 reduced a 1.83 km detour to about 126 m. The planner warns about flood gates in both directions. Keep the Guoshun and Raohe crossings distinct from the wall stairs.
- Xinyi works on two levels. Keep Shan Ti Avenue and the elevated Sky Way separate and connect at the stairs. Follow the visitor entrance at Thermal Valley and the old temple frontage at Longshan. The Botanical Garden and Shilin Residence have separate approaches during garden hours. At Taipei Zoo the direct walk to the gondola is useful. A trip to the far riverbank and back along large roads had little to recommend it.
- The reserved sources exposed a hard map edge south of Gongguan. G565 and G544 support the cut through Jingmei Market past Jiying Temple. G499 and G352 offered a quieter rival for Yongkang via Lishui and Chaozhou to the university art museum. G218 links the memorial garden with the tobacco works. G557 and G199 suggested the former bottle cap factory. The same ground around the Dome and Songyan serves several onward walks.
- An accidental shortcut around a block does not make a good loop. The 433 m circuit through Nanjichang Night Market has a reason to be short. Let it qualify from the market entrance if there is time to finish it.
- From the Nylon Cheng Memorial Museum to Dazhi, going around the steps saves a minute over the shortest route. That choice holds at budgets of 60 and 62 minutes. At 63 minutes Liberty Lane and the garden apartments fit too, still avoiding the stairs.
- Shilin has two different walks. Follow the museums and pastry shops into the market, or climb from Jiantan to the North Eye viewpoint on the mapped steps. Allow for the descent. At the other end of town, stay on the Daonan river path to Taipei Zoo. The gondola transfer takes nine minutes on foot. The walk among the animals starts separately inside the gate.
- Use signed trailheads, buses and a separate trail guide for the hills. Keep the grassland stiles at Qingtiangang, the arrow bamboo circuit and visitor viewpoint at Xiaoyoukeng. Omit the Qixing and Jinmianshan summits. The Xiangshan walk stops before the broken access chain to the rocks. Verify gate status, garden works, livestock controls and trail conditions on site.

## Singapore

- Cross the bay twice. The stronger Marina Bay circuit follows the public Collyer Quay passage outside the hotel. A path a few meters away has a different access rule. Boat Quay keeps the paved pedestrian link at Bonham Street but excludes the nearby gate across South Canal Road.
- Compare Kampong Gelam, the Hindu flower stalls, Bugis and the civic district at street level. East of the river follow Joo Chiat both ways, on the shop street or through the lanes of colored houses. Shared portions have the same grades. The Little India example uses the walk by the flower sellers and the approach to the neighboring temples on Waterloo Street.
- NParks’ [closure map](https://www.nparks.gov.sg/docs/default-source/notices-docs/31-jan-2025-mfp-footpath-closure-at-mt-faber-loop_updated.pdf?sfvrsn=8d9588cd_1) shows the steep Faber Point route around the damaged footpath. Keep the high Forest Walk, Alexandra Arch and the visitor gate from HortPark towards Kent Ridge. Its published hours match the mapped conditional pedestrian gate. Retain the notices for shared paths and clipped segments in the book and compiler. The map is an edition, so check the temporary restrictions again before reinstating any route.
- The bridge works at Bishan, the repair near Eagle Point, the closed Berlayar Creek boardwalk and an imprecisely located closure in East Coast Park Area D all change which lines to offer. Use separate starts on either side of Area D. Stay off reserve paths with missing permissions and the one-way TreeTop crossing. The longer reservoir walks need extra time in the heat.
- Mandai’s [public boardwalk](https://www.mandai.com/en/mandai-boardwalk.html) and the River Wonders gate are different approaches. Use the plaza for the zoo visit. In the west precinct a nearby path along the road could give the wrong impression about where to enter. Use the 270 m public walk between Bird Paradise and Rainforest Wild. Stop before Entrance Gorge and take the shuttle between the west and east precincts. Keep the far turn when editing a walk between the two boardwalk entrances. Use land-only routes on Pulau Ubin, Kusu and St John’s to Lazarus. Check tides, return boats and reserve hours.
- The independent challenge added Mount Imbiah, the crossing from Adventure Bridge to Kelong Bridge, the village ruins in Thomson Nature Park and a short waterside walk near Yishun Dam (G262, G416, G177). L4516 helped check Fort Canning. These are separate starts even without nearby attraction pins.

## Seoul

- The north and south paths below Cheonggyecheon offer different exits. For the Euljiro walk, follow the falling water past Gwanggyo and turn up at Supyogyo for the workshops and beer alleys. Keep the bridge deck and the water’s edge separate at Baeogae. The apparent crossing between levels has no stairs there. In rain, obey closures and leave by an open exit.
- The city’s Bukchon visitor map (S1807) changes the shape of a day. Keep the restricted lanes on a separate walk from Bukchon-ro to Samcheong-ro with a daytime notice. Gyedong, the craft museum, Wonseo and the western slopes still work without the timed section. Use public Seosulla-gil at Jongmyo, avoid a side gate to Changgyeonggung and give Seolleung an alternative outside the paid grounds.
- Trace both sides of the hills. Give the last rocky stretches of Inwangsan more time than the approach from Sajik. Keep this time allowance even if a neighboring path lacks slope data. The wall over Naksan links to the theater streets and the former sewing district. On Inwangsan stop the hard climb at the summit and provide a separate lower woodland walk around to Yun Dong-ju’s hill. S1987 gives the weekly hiking closure, S2036 and S2043 help set realistic expectations for the climbs. Avoid the gated northern mountain and the need for any off-trail return.
- Walk the railway park to Hongdae, Mangwon Market to the river and on the approaches to both sides of the Han. Use the signed hours at Seonyu Bridge and check water levels before Jamsu Bridge. Offer Seorae’s island paths with their own start. The Seokchon circuit stays on shore, away from the ticketed bridge to Magic Island.
- A check against other accounts of the city led to the west steps of Noksapyeong overpass for the view of Namsan (S472), strengthened the Mangwon picnic walk (S3699) and helped check the shops at Seongsu (S506). After testing the first collection, add Sinchon to Ewha, the arts plazas in Seocho and the walk under the railway to the Noryangjin market approach.

## Bangkok

- Follow the river on foot where it works. The narrow lane from the western stairs of Taksin Bridge leads to the Charoen Nakhon pavement. Restoring this mapped connection shortened the trip from the express boat approach to ICONSIAM from about 7.1 km to 1.4 km. The last part to the pin is outside the line. Cross on the pedestrian level and check access to the stairs.
- Keep the two parks connected. Use the Lumphini gate forecourt, the Green Mile ramp and the long elevated walk through Benjakitti. The northeast park gate brings the Asok approach down from about 2.1 km to 1.2 km. A separate circuit takes in the water gardens from above and below. Route timing depends on park hours (B2175, B2584) and access to the elevated sections.
- Distinguish Sampeng’s wholesale alleys from Yaowarat at night and from the warehouses of Song Wat. The supporting accounts (B799, B2307) helped check which lanes run through. Move between the parts yards, old shophouses and river churches in Talat Noi. A separate church passage repeated the same ground and was dropped.
- Keep paid Wat Pho visits separate from trips on Thai Wang Road. Offer Chao Phraya Sky Park with the city’s 5 am to 8 pm notice. Try the short Wang Lang market circuit on the far bank. Check actual boat service for onward travel. Around Sam Yot, look for the old breakfast shop and royal theater on the way to the market.
- The clock makes a good landmark among the Chatuchak aisles. Give Or Tor Kor its own approach by Kamphaeng Phet exit 3 (B323). Keep Chatuchak Park separate where the map cannot confirm passage at a gate. In the south, show the Bang Khun Thian path to the Gulf one way. Allow at least two hours for the 7.4 km return trip and arrange the ride home.
