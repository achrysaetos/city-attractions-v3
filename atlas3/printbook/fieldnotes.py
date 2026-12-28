"""Hand-edited visits for the field sampler. IDs resolve against the approved Atlas.
Durations are suggested planning allowances. Fixed dates in the copy are checked
against the current source notices by build.py. See README.md for updates.
"""
from dataclasses import dataclass

CITIES = "sh ty ky os sz bj tw hk sg".split()
SCRIPT = {c: ('jp' if c in ['ty','ky','os'] else 'tc' if c in ['tw','hk'] else 'sc') for c in CITIES}

@dataclass
class Plan:
    city: str
    title: str              # the exact named outing in the atlas
    time: str               # editorial time budget
    begin: str              # daypart
    arrival: str
    advice: str
    advice_title: str
    stops: list             # (ID, optional short display title, on-site notes)
    notice: str = ''        # optional access link for advice
    short: str = ''         # optional short display title for print
    @property
    def name(self):
        return self.short or self.title

PLANS = [
Plan('sh', 'Curtain call at Shiliupu', '3 hours', 'Late afternoon to dusk',
     'Walk east from Yuyuan Garden station to the plaza at 600 East Zhongshan No. 2 Road. Use a marked crossing to reach the river.',
     'Use the name on your ID and take it with you. Follow the pier and boarding time on your ticket. Leave room for check-in.',
     'Boarding', [
     ('t14159368', '', 'At the centre of the shops, a curtain of metal tubes wraps the arts building. Ask when it will move. The exhibitions have separate admission.'),
     ('c98472', 'Huangpu River cruise', 'The pin marks Shiliupu Area 2 at number 551 for the standard 45-minute cruise. Watch the towers of Pudong slide past the old banks on the opposite shore.'),
     ('t3803001', 'Long Bar at the Waldorf Astoria', 'Follow the embankment north to 2 East Zhongshan No. 1 Road. Sit at the restored 34-metre counter in the former Shanghai Club for a classic cocktail.')
     ], 'c98472'),

Plan('sh', 'Once a factory floor', '3 to 4 hours', 'Morning into lunch',
     'Use Jiangning Road station for the walk to Suzhou Creek. Find the planted terraces at 600 Moganshan Road.',
     'Some galleries close on Mondays. If your time is short, choose a single open show and leave daylight for the monastery.',
     'Gallery days', [
     ('t33368286', '', 'Walk to the creek side of the shopping complex. From here you can follow each concrete column up to the tree growing at the top, like a hillside in steps.'),
     ('w31678', '', 'At 50 Moganshan Road, use the gallery notices to choose a show of contemporary Chinese art. Follow the numbered brick mills into the rear courtyards.'),
     ('c75617', '', 'Head south to 170 Anyuan Road for the pale jade carvings in richly painted halls. Check access to the Jade Buddha Hall and respect worship and photo restrictions.')
     ]),

Plan('ty', 'Shibuya in three views', '2 hours', 'Afternoon',
     'Start on the second-floor link from Shibuya Station to Mark City. The city changes scale as you move from mural to crossing to roof.',
     'Book a timed entry for Shibuya Sky. Wind or rain can close the roof. If it closes, try the record shops in Udagawacho.',
     'Roof access', [
     ('w120279', '', 'Step aside from the commuters to see Taro Okamoto’s mural in full. An exploding skeleton dominates his response to the atomic bomb.'),
     ('c10558901', 'Shibuya at Hachiko', 'Find the Hachiko statue by the station. For a longer loop after crossing, head up Koen-dori to Parco and the bookshops beyond.'),
     ('w5907072', '', 'Watch one full signal cycle from the pavement. Cross diagonally with the crowd toward QFront and keep moving.'),
     ('w420891', '', 'Double back to the east side of the station for Scramble Square. From the deck, find the crossing again, then trace the railway toward Shinjuku.')
     ]),

Plan('ty', 'Paper and leather in Kuramae', '4 to 5 hours', 'Weekend or public holiday',
     'Start near Kuramae at 1-6-2 Misuji. Book the notebook first and allow a gap before your leather workshop.',
     'Kakimori closes 30 Dec 2026 to 4 Jan 2027. Komagata Dozeu also takes several days off in January. Check both calendars.',
     'Holiday dates', [
     ('w393953', '', 'Choose the cover, paper stock, rings and fastening for a notebook. Reserve your order on weekends and holidays. Ink consultations always need a booking.'),
     ('j277820690', '', 'Continue east to 4-21-10 Kuramae. Reserve a weekend or holiday session with a leather artisan and ask about shaping a cowhide card case.'),
     ('w1183472', '', 'Walk north toward Asakusa for a restaurant founded in 1801. Try whole loaches in a shallow pan with scallions and shaved burdock. Closed 31 Dec 2026 and 1, 12, 18, 21, 25 and 28 Jan 2027.')
     ], 'w393953'),

Plan('ky', 'From the veranda to the wheel', '3 to 4 hours', 'Early morning',
     'Begin at the Nio Gate on Kiyomizudera’s west approach. The descent includes steep steps. Allow extra time for crowds.',
     'Reserve the pottery wheel before picking a start time. Check how you can collect your work after it has been fired.',
     'Before booking', [
     ('w777', '', 'Continue past the main hall to Okunoin. The side view reveals how an interlocking timber frame carries the stage over the wooded slope.'),
     ('w36789', '', 'Descend from Kiyomizuzaka. Look below the tiled eaves for pottery and pickles, then step into Ninenzaka for the wooden shopfronts.'),
     ('j3030237582', '', 'Return to the top of the Ninenzaka steps and turn west on Yasaka Street. Shape a cup or bowl on an electric wheel and choose a glaze.'),
     ('w115685', '', 'Walk beyond the pagoda and look back up the lane. Count the five tiers of eaves above the roofs from the public street.')
     ]),

Plan('ky', 'Ink, fans and tea', '5 to 6 hours', 'Breakfast into afternoon',
     'Start on Sakaimachi near Karasuma Oike. Set aside two hours for the scroll lesson and ask about the teaching language.',
     'Ippodo and its tearoom close on the second Wednesday each month. Aim to arrive well before the last tea orders at 4.30 pm.',
     'Last tea', [
     ('w905255', '', 'Order Kyo no Choshoku before 11 am for ham, eggs and salad. The Pearl of Arabia blend comes with milk and sugar unless you ask for black.'),
     ('w5844827', '', 'Compare the ribs and folds of hand fans. Ask to see the second-floor ceiling, where 48 artists contributed paintings in 1902.'),
     ('t8642741', '', 'Head north to 199 Tawarayacho for a booked lesson. Practise changing brush pressure on a single character, then finish it with your own red seal.'),
     ('w368965', '', 'Find the old tea jars at the Teramachi shop. Ask at Kaboku about brewing your own sencha or shaded gyokuro.')
     ], 'w368965'),

Plan('os', 'Above the railway', '4 to 5 hours', 'Lunch to sunset',
     'Start at Umeda station for Hankyu. Cross to JR Osaka Station, then follow signs for the north exits and Grand Front.',
     'Kindai closes 31 Dec 2026 and 1 Jan 2027. If the rooftop closes in high winds, spend longer in the gardens below it.',
     'Before you go', [
     ('w126075', '', 'Look for an exhibition in the stepped ninth-floor square and go up one level to browse stationery and crafts at Umeda Souq.'),
     ('c82412', 'Umeda at Clock Plaza', 'Follow the signs for Toki no Hiroba. From the plaza above the tracks, watch trains slip under the station roof.'),
     ('w2611680', 'Kindai Fisheries Lab, Grand Front', 'Go to level 6 in the North Building. Ask which cuts of university-farmed bluefin are on the day’s sashimi menu.'),
     ('w126078', '', 'Walk west through Umekita to Tadao Ando’s Wall of Hope. Cross Wonder Square beneath the towers for a wooded stream and waterfall.'),
     ('w115127', '', 'Find the outdoor observatory entrance below the towers. Ride the diagonal escalator for a rooftop walk with views of the Yodo River.')
     ], 'w2611680'),

Plan('os', 'West of the arcade', '2 to 3 hours', 'Late afternoon to evening',
     'From Yotsubashi station, head to 1-10-28 Nishishinsaibashi for coffee. The rest of the walk runs south through Amerikamura.',
     'Bring coins for pinball. If you have time for just one game, try a mechanical table and listen for the bells behind the score.',
     'On the floor', [
     ('w26968', '', 'Choose a flavour you like, from chocolate to a sharp fruit note. Ask the barista to pair a single origin with a roast level and brewing method.'),
     ('t6884802', '', 'Head up to level 3 of Shinsaibashi Bigstep. Among more than a hundred working pinball tables, compare a 1970s machine with a recent release.'),
     ('w37116', '', 'After dark, continue to 2-13-3 Nishishinsaibashi. Order at the bar and ask for a two-player game on one of the older Japanese consoles.')
     ]),

Plan('sz', 'The electronics trade', '3 hours', 'Morning',
     'Take Huaxin Exit C for the east wing of the Pavilion Hotel. After tea, return to the station end of Huaqiangbei Road and head south.',
     'For just the hardware, start at Huaqiang North, Exit A on Line 2 or E2 on Line 7. Compare the finished devices with the parts sold at SEG.',
     'Short version', [
     ('c258040', '', 'Ask for the picture menu. Try garlic prawns over folded Chencun rice sheets with crisp spring rolls wrapped in taro threads.'),
     ('w6588524', '', 'Follow the pedestrian strip south. Pause at the Yuanwang Digital Mall phone counters and see how dealers sort handsets.'),
     ('w7009247', 'Huaqiang Electronic World, Building 2', 'Look for 二店 on the curved glass building at 1015 Huaqiangbei Road. Try a drum kit or a dancing robot before buying.'),
     ('w147897', '', 'At number 1002, start with the ground-floor sensors, chips and connectors. Go up to floors four to six for computers and repairs.')
     ]),

Plan('sz', 'From the wheel to the water', '2 hours', 'Late afternoon to dusk',
     'Come from Linhai station to the east end of OH Bay. The wheel needs a separate ticket. Leave time to walk back along the bay.',
     'On Tuesdays, the wheel normally starts at 2 pm, or 6 pm on the last Tuesday of the month. Check for changes to inspection days.',
     'Tuesday hours', [
     ('c112647075', '', 'Ride at dusk for a view of the buildings lighting up. From above the curve of the shore, pick out the roof of the Bay Opera. If the wheel is closed, you can start the waterfront walk at the visitor centre.'),
     ('c94560231', '', 'Walk west to the visitor centre just east of the Bay Opera. Follow the promenade past the sweeping roof towards the beach and skatepark. The beach signs read 港湾沙滩.')
     ], 'c112647075'),

Plan('bj', 'Gold, rice cakes and copper pots', '3 hours', 'Before lunch',
     'Begin near Inner Guang’anmen station. Walk east to Niujie station and turn south. Aim for the halal supermarket at number 5.',
     'If Jubaoyuan is busy, take a number at 5-2 Niujie before browsing the rice cakes next door. Keep an eye on your turn.',
     'Beat the queue', [
     ('c31683638', 'Caibai Jewellery, Caishikou', 'Compare wedding bangles, longevity locks and zodiac charms. Ask for the cost of the gold and the workmanship separately.'),
     ('c10530007', '', 'Pass the halal butchers and snack stalls on your way south. Walk on for a view of the mosque’s traditional tiled gateway.'),
     ('c11087051', '', 'At Baiji on the supermarket’s ground floor, buy sweets by weight. Try sticky purple rice cake and smooth yellow pea squares.'),
     ('c11085893', '', 'Try warm sesame flatbread with dipping sauce as the charcoal heats up. Swish hand-cut mutton and beef tripe in the copper pot.')
     ]),

Plan('bj', 'A chairlift to the wall', 'Full day', 'Daylight visit',
     'Plan transport to Mutianyu in Huairou. The map shows the foot of the ridge. From the shuttle stop, follow signs for the eastern chairlift.',
     'Carry the original passport used to book. Check weather limits and the last ride down before you board. Keep your return ticket.',
     'Return trip', [
     ('c75609', '', 'Daytime access runs from towers 1 to 20, subject to closures. Buy wall admission and the chairlift ride separately. The western cable car reaches a different part of the ridge.'),
     ('c134063452', '', 'Ride the open chairlift to Tower 6. Look along the ridge toward the three linked towers at Zhengguantai and turn back in time for the same station. For the slide down, use the hand control to set your pace.')
     ], 'c75609'),

Plan('tw', 'Dumplings and shaved ice', '3 to 4 hours', 'Lunch into afternoon',
     'Start east of Dongmen station at the Xinsheng dining room, 277 Xinyi Road, Section 2. Take a queue number for a table.',
     'If lunch runs long, go straight to Lane 6 for gifts. Leave room for a shared bowl of fruit ice on the way to Jinhua Street.',
     'Short version', [
     ('w2321241', '', 'Look at the fine pleats on the pork xiaolongbao as the bamboo steamer opens. Add a basket of taro buns to share.'),
     ('w1145204', '', 'Walk back to Dongmen Exit 5. Head south toward the park and look down the lanes for a tea room or a scallion pancake.'),
     ('w3543000', '', 'At 11 Lane 6, compare fabrics and stationery. Look for designs drawn from old window grilles and striped market bags.'),
     ('w5038216', '', 'Turn off Lishui Street to 11 Lane 7. Ask about seasonal fruit for a bowl of shaved ice arranged like a plated dessert.'),
     ('w4878032', '', 'Follow the verandas of the prison staff’s former homes from Jinhua Street. Look for a surviving piece of the prison wall.')
     ]),

Plan('tw', 'Railway sheds and print shelves', '4 to 5 hours', 'Morning into afternoon',
     'Begin on Civic Boulevard near Nanjing Sanmin. The museum opens in stages, so check which repair sheds you can enter.',
     'Book a two-hour class at HUBOX. Instruction is in Chinese. Children must be six or older, with an adult beside them through age ten.',
     'Workshop', [
     ('w4884910', '', 'Enter at 50 Civic Boulevard, Section 5. Look for the heavy machinery once used to keep locomotives running in the vast Taipei workshops.'),
     ('w19890', '', 'Use marked crossings to reach the former tobacco factory. Walk from the boiler house into the courtyard and pick a design exhibition.'),
     ('w454355', '', 'At 88 Yanchang Road, browse the third-floor book and music hall. The lower floors with stationery and craft counters close earlier.'),
     ('kk12030', '', 'On level 2, fit pipes to an engraved base to make a lamp. Check the plug and voltage before booking. Special fittings may cost extra.')
     ], 'kk12030'),

Plan('hk', 'From the bank lions to Garden Road', '3 hours', 'Daylight into dusk',
     'Start in Statue Square near Central station. The walk climbs uphill. Plan to double back from the park for the tram.',
     'Leave time for a queue at the lower terminus and check conditions at the top. If the view is lost in cloud, linger at the park instead.',
     'Peak views', [
     ('c10524147', 'Central at Statue Square', 'Find the bronze lions at Norman Foster’s HSBC. Look east to the diagonal braces of I. M. Pei’s Bank of China Tower.'),
     ('w121635', '', 'Go uphill to 4 Garden Road. Between services, look along the nave for cane-backed pews beneath the stained glass.'),
     ('w388194', '', 'Walk from the lake past the waterfall toward the raised walkway in the Edward Youde Aviary. Check the aviary’s separate hours.'),
     ('w19173', '', 'Return to 33 Garden Road. Sit on the right going uphill and watch whole rows of towers appear to lean as the track steepens.')
     ]),

Plan('hk', 'Incense and jewellery studios', '3 to 4 hours', 'Afternoon to evening',
     'From Sheung Wan station, go uphill to the antiques stalls of Upper Lascar Row, also known as Cat Street.',
     'Visit the temple in daylight. Check the PMQ directory for open studios before crossing the courtyard. Save the cocktail for evening.',
     'Studio hours', [
     ('w1081425', '', 'Order a latte with longan honey in a patterned Chinese cup. Leave time to look over the antiques stalls outside.'),
     ('w19175', '', 'Look for the bronze bell and incense coils at this temple to the gods of literature and war. Give worshippers room.'),
     ('w449305', '', 'Follow Hollywood Road toward 35 Aberdeen Street. Former police quarters house small studios. Find Obellery jewellery in Block B, H402 and H403.'),
     ('w397346', '', 'Look down the bar for the distilling equipment. Taste the foam on the Earl Grey Caviar Martini first.')
     ]),

Plan('sg', 'From the wet market to a teapot', '3 hours', 'Breakfast into late morning',
     'Begin at 531A Upper Cross Street near Chinatown MRT. Check the cleaning calendar before you set out.',
     'If the first queues are long, head for the wet market while it is still busy and go upstairs for beef brisket noodles afterward.',
     'Second breakfast', [
     ('w417126', '', 'Check both hawker floors. Choose Ah Heng’s curry chicken noodles or the smoky flat rice noodles at Outram Park Fried Kway Teow Mee.'),
     ('w67910', '', 'Take the old commercial lanes to 335 Smith Street. Head downstairs to see baskets of dried ingredients and tanks of live seafood. The hawkers are on level 2.'),
     ('t324771', '', 'Continue to the restored shophouse at 9 Neil Road, opposite Maxwell MRT Exit 3. At the retail counter, compare the aromas of oolong and pu’er, then match a pot to your choice.')
     ]),

Plan('sg', 'Under the Supertrees', '4 to 5 hours', 'Afternoon into evening',
     'Come from Bayfront MRT via Dragonfly Lake. Check the two conservatories’ separate maintenance dates before choosing a ticket.',
     'From 27 Nov 2026 to 3 Jan 2027, you need a Christmas Wonderland ticket after 5.30 pm in the grove. Watch free from World of Plants.',
     'Seasonal entry', [
     ('w19189', '', 'Walk through the Heritage Gardens to the base of the Supertrees. Look for the spice garden and for ferns and orchids on the steel structures.'),
     ('w67869', '', 'For a single conservatory, choose this one for the high walk. Take the lift up, then descend through mist beside a 35-metre waterfall.'),
     ('w67868', '', 'Alternatively, head here for baobabs, olive trees and seasonal flower beds. Check the Flower Field calendar for the current display.'),
     ('d6306918', '', 'Return to Supertree Grove for the evening show. Check the time and find a view of several crowns lighting up to music.')
     ], 'd6306918')
]

# Additional visits are independent choices; some have a separate start point.
@dataclass
class Extra:
    city: str
    key: str
    lead: str
    note: str
    start_label: str = ''

EXTRAS = [
('At the water’s edge', 'Three ways to watch a city change in the evening.', [
 Extra('sh','c75611','Start where East Nanjing Road meets the river.',
       'Walk south at dusk past the Customs House clock and old HSBC building. Look across the working boats to the towers of Pudong.'),
 Extra('os','w852','Begin on Ebisubashi after dark.',
       'Walk east past the giant crab and cross at Tazaemon Bridge. Return by the canal for the reflections. Glico ended the old display in November 2026 and plans its next running man for spring 2027.'),
 Extra('hk','t2228870','Board at Central Pier 7 for Tsim Sha Tsui.',
       'Watch the towers on both shores from the green-and-white ferry. As you approach Kowloon, look for the clock tower at the landing. Continue east along the waterfront if you have time.', 'Central Star Ferry Pier 7')
]),
('An early start', 'A temple, a shrine and a garden before the crowds or heat.', [
 Extra('ty','w970','Walk in under the red lantern at Kaminarimon.',
       'Continue toward Hozomon, then turn to see the huge straw sandals on the gate. Pass the incense burner and climb to the Kannon hall. Look across the courtyard for the five-storey pagoda.'),
 Extra('ky','w776','Approach from Inari station and carry water.',
       'Follow the twin rows of gates toward Yotsutsuji. Look back for the donors’ names on the posts. Allow extra time for a summit loop. Shrine parking closes to private cars from 30 Dec to 6 Jan.'),
 Extra('sg','w19194','Enter through Tanglin Gate for Swan Lake.',
       'Look for the cast-iron gazebo and follow the Walk of Giants before the heat builds. Compare the forest canopy with the formal collection in Palm Valley.', 'Tanglin Gate')
]),
('Views and treasures', 'Plan around the weather, ticket releases and exhibition dates.', [
 Extra('sz','c46835160','Check the haze before buying a deck ticket.',
       'From Shopping Park station, use the observation entrance at 5033 Yitian Road. The 116th floor puts the grid of Futian at your feet. In clear weather, look for the hills across the Hong Kong border.'),
 Extra('bj','c75595','Book seven days ahead at 8 pm Beijing time.',
       'Entry, Treasure Gallery and Clocks Gallery require separate bookings. There are no same-day sales. At Meridian Gate, show the passport used to reserve. Walk north from grand terraces to private rooms.'),
 Extra('tw','w953','Check the Taipei display list before travelling.',
       'Choose two or three galleries, perhaps bronzes and carved jades. A December 2026 guide places the Jadeite Cabbage in Chiayi through 7 March 2027. Check its return if it is the reason for your trip.')
])
]

