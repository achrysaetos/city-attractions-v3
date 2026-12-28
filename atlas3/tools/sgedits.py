from siteedit import *
a=Edition('sg')
a.put('join','w19215|t310895','w505002|c71519160')
a.put('prior','w1706123|w1706123|This entry is for the concert hall. Ratings for the combined theatre and hall are separate.')
a.drop('w19215','The second listing is for the same Armenian church on Hill Street. Its 4.2 from 119 brings the combined rating below the smaller-sample threshold. The exterior fits the Hill Street walk.')
a.present("""w505002|E|12|Canopy Park at Jewel Changi|星空花园|Rooftop play gardens|High above the airport shops, a walk through sculpted hedges leads to slides, artificial mist and pockets of seasonal flowers.|Go to level five on the public side. Allow time before check-in. The Discovery Slides have a 110 cm minimum and the bridge and nets require separate tickets.|https://www.jewelchangiairport.com/en/attractions/canopy-park.html|The airport confirms both language names for this specific park. Its own reviews clear the two-platform rule. The play equipment and roof gardens offer a different visit from the mall.""")
a.discovery([
 ['S','Armenian Church','https://www.openstreetmap.org/way/172368093','2026-12-27','The mapped church and the Armenian Apostolic Church of St Gregory the Illuminator at 60 Hill Street are the same building, with markers within seven metres.','w19215 t310895'],
 ['E','Canopy Park at Jewel in Chinese','https://www.jewelchangiairport.com/zh/attractions/canopy-park.html','2026-12-27','The operator uses 星空花园 for Canopy Park on level five. Both pins are identical. The Discovery Slides and Foggy Bowls lie within the park. Other tickets are available for the bridge and nets.','w505002 c71519160']])
a.more("""w393402|n10310520680|Event Plaza, The Shoppes at Marina Bay Sands, 2 Bayfront Avenue|The walk starts at Spectra on the bayfront event plaza.
w67862|n11881020480|Read Bridge, Singapore River|Start by the Read Bridge marker to cross the river.
d3650372|n6497741100|Boat Quay at South Bridge Road|Identify the upstream end of the shophouses by the Boat Quay marker near Elgin Bridge.
w67863|n2628440235|Robertson Quay at Alkaff Quay|This is the stretch of the river on the walking route, beside the painted bridge.
c80615|w508994096|Masjid Jamae, 218 South Bridge Road|The public walk starts outside the mosque.
t3512383|n365288955|Corner of Haji Lane and Beach Road|Start on the Beach Road side before heading inland.
w67899|n236347539|Corner of Arab Street and Beach Road|Use the end of the street by Beach Road.
w67877|n74368120|Orchard Road at Scotts Road, outside Orchard MRT|The walk begins at the junction by TANGS.
w393650|n6370603362|Dempsey Road, by REDSEA Gallery|Begin at the gallery in the former barracks.
w19192|n6589739733|Beach Station, Sentosa Express|Public starting point for the coastal walk. The centre of the island is over a kilometre away.
w30593|n5146094010|-|Use the public entrance by the other Mandai parks.
w19199|n4400965615|-|Start at the Night Safari ticket office near the approach from Mandai.
w212734|w98748650|Wetland Centre, Neo Tiew Crescent|Start at the western wetland centre near the migratory bird trail.
c10570070|w46595147|Suntec City Tower 2, unit 01-K8|The operator specifies this tower for check-in.
w30710|n9893218535|Public pavement opposite 19 Koon Seng Road|The houses face Koon Seng Road, one turn off Joo Chiat Road.""")
for k in ('w28070','w418605'):a.start(k,'w174718381','Changi Point Ferry Terminal','Bumboat to Ubin')
a.start('w75235','n245174757','Venus Drive at Upper Thomson Road','Trail approach')
a.start('w979134','n209451110','Lakeside MRT','Garden approach')
a.start('w571766','w937994805','Punggol Settlement','West gate approach')
a.put('address','w28070|Ubin Village at the jetty, Pulau Ubin','w387748|Jewel Changi Airport, 78 Airport Boulevard','t324771|9 Neil Road','t7218608|Far East Plaza, unit 02-73, 14 Scotts Road','c139031000|Marina Bay Street Circuit, pit straight. Use the entrance on the ticket.','c140771862|Supertree Grove, Gardens by the Bay, 18 Marina Gardens Drive','w30610|Telok Blangah Hill Park, approach to Henderson Waves','w505002|Level 5, Jewel Changi Airport, 78 Airport Boulevard')
a.features("""w393402|w74647|Marina Bay|滨海湾
w19189|w8948482|OCBC Skyway|华侨银行空中走道
w67863|-|Robertson Quay|罗伯逊码头
w19192|-|Palawan Beach|巴拉湾海滩
w19192|-|Tanjong Beach|丹戎海滩
w67877|t592883|Emerald Hill|翡翠山
w30610|-|Henderson Waves|亨德森波浪桥
w387748|-|Rain Vortex|雨漩涡
w28070|-|Pekan Quarry|-
w28070|-|Puaka Hill|-
w979134|-|Rasau Walk|-
w67910|-|Chinatown Complex Food Centre|牛车水大厦熟食中心""")
a.permits("""w387748|Waterfall maintenance|https://www.jewelchangiairport.com/en/attractions/rain-vortex.html|Check for maintenance from 4 to 11 January affecting the Rain Vortex, Forest Valley and light show.
d6306918|Seasonal tickets|-|Through 3 January 2027 a Christmas Wonderland ticket is needed in the grove after 5.30 pm. The view from World of Plants is free.
c140771862|Through 3 Jan 2027|-|The current edition runs from 27 November 2026 to 3 January 2027. Tickets are valid only for the specified date and session.
c139031000|Race weekend only|-|The 2027 planning map separates the pit, Empress and Padang grandstands. Confirm circuit dates and the entrance for your ticket before booking.
w19189|Evening access|https://www.gardensbythebay.com.sg/en/things-to-do/attractions/supertree-grove.html|From 27 November 2026 through 3 January 2027 the grove requires a Christmas Wonderland ticket after 5.30 pm.
w19198|Temporary entrance|-|From 6 January to the end of July 2027 use the external walkway near Tower 1 during Tower 3 lobby works.
w19196|Gallery renovation|https://www.nationalgallery.sg/sg/en/visit.html|The UOB Southeast Asia Gallery is closed until late 2027. The DBS Singapore Gallery remains on view.
w19205|Closed 12 Jan 2027|https://www.chinatownheritagecentre.com.sg/plan-your-visit|The centre plans to close for maintenance on 12 January 2027.
w212776|Bridge repairs|-|Follow the signed alternatives to two footbridges through 13 February 2027.
w1588999|Boardwalk closure|-|Skip the Berlayar Creek boardwalk during repairs through March 2027.
w74861|Summit works|-|Check current trail notices during demolition work at the summit, scheduled through March 2028.
w571766|Trail detours|-|Track and boardwalk works require diversions through March 2027. Check the map before heading out.
w60561|Beachfront works|-|Check the current cycling route for diversions around the 2027 works.""")
a.remarks("""w387748|Use the public side of the airport. Take in the waterfall from the railings before climbing a garden trail for a different view.
d6306918|Check the evening showtimes. Arrive early enough to find a spot with a clear view of several treetops.
c140771862|Choose a timed evening session and check the entrance map before leaving Bayfront MRT. Bad weather can affect the programme.
w19189|Walk from Dragonfly Lake through the Heritage Gardens to the base of the Supertrees. Leave time for the colonial spice garden.
w19198|Reserve a timed visit and follow signs for the observation deck. The pool on the roof is for hotel guests.
w19196|Start on level two of the City Hall Wing in the DBS Singapore Gallery and look for landscapes by Georgette Chen.
w19205|Take Chinatown MRT exit A to 48 Pagoda Street. Reserve a time to look inside the tailor’s shop and the upstairs living cubicles.
w212776|Follow the river on the paths above the banks in dry weather. Use the signed crossings to explore both sides.
w1588999|Pair the gun positions at Fort Pasir Panjang with a walk down to the rocky shore by the Red Beacon.
w74861|Start at the visitor centre. On a hot day, tackle the steep paved climb early and take water.
w571766|From Punggol Settlement follow the waterfront toward the west entrance. Bring water and leave before the park gates close.
w60561|Rent a bicycle for the stretch from Marine Cove to the lagoon. Check the rental return options before setting out.
d18560037|Find unit 02-01 inside Sim Lim Square and ask for the fried egg with the salted egg chicken and keropok.""","Separated short-term notices from standing visitor advice and checked the approach.")

