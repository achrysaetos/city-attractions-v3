"""Add two walks grounded in specific public paths and check the access date."""
from siteedit import *
a=Edition('sz')
a.put('types',['c151080909','R'])
a.put('join',['c56683113','t28129817'])
a.put('why',['c56683113','The additional one-review page carries the full name of the Shekou arts centre. Keep the more precise pin on Wanghai Road.'])
a.legs2("""Lotus ponds and jewellery counters|In early summer start at Honghu’s east gate for lotus flowers. Go back towards Honghu station and use the crossings towards Tianbei Fourth Road. Look for the jewellery counters by Beili North Road. Turn south down Beili South Road, then east on Tianbei Third for lunch at Donghai.|c83255 c15536665
The Wave Walk to the Minghua|Start with a booked bridge sailing from Shekou Cruise Center. On return walk to K11 ECoast and follow the public Wave Walk towards Sea World Culture and Arts Center. Turn inland for the Minghua, a former ocean liner in a lake by the plaza. Allow daylight for this section or take Line 12 from Taiziwan to Sea World.|c111985046 c10558635
Ink paintings and factory studios|Check what’s showing at the He Xiangning Art Museum. After the exhibition use the crossings at Overseas Chinese Town station to head north, then east along Qiaocheng East Street. Go up Shantou Street into the galleries at OCT Loft. Leave time for the short evening walk to the East Market.|c83429 c18097342
Dim sum and market lanes|Take Exit F at Laojie and start with lunch upstairs at Tang Palace. Back at street level, walk the Dongmen lanes and look for Siyue Academy away from the busiest clothing stalls. At Laojie you can join the evening walk or take the metro home.|c258103 c10558976""")
a.discovery(['A|Shekou Wave Walk|https://www.amazingshenzhen.com.cn/content/2026-04/14/content_32014827.htm|2026-12-27|The route passes the Sea World Culture and Arts Center and terminates at K11 ECoast. Use this southern section in reverse from the terminal side.|c111985046 c10558635',
'A|Waterfront venues|https://www.amazingshenzhen.com.cn/content/2026-09/02/content_32162455.htm|2026-12-27|The Taizi Bay shoreline between the cruise terminal and the arts centre includes a coastal sports facility.|c111985046 c10558635',
'A|Shuibei|https://www.amazingshenzhen.com.cn/content/2024-05/10/content_30929915.htm|2026-12-27|The jewellery district extends along Beili North Road. The international centre is a different building from the southern jewellery exchange by the Tianbei intersection.|c83255 c15536665',
'A|Shuibei trading centre|https://www.openstreetmap.org/way/1241339621|2026-12-27|The building sits along the commercial strip by Tianbei Fourth Road north of the dining stop.|c15536665',
'A|Shantou Street and Qiaocheng East Street|https://www.openstreetmap.org/node/1116415356|2026-12-27|The street to OCT Loft meets Qiaocheng East Street northeast of the museum.|c83429 c18097342'])

