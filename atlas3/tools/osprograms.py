from program import *
from siteedit import Edition
c='os'
def accept(i,location,addr,notes,reason,what):
 url=exact(c,i)[1]['source']
 add(c,i,location,addr,notes,reason,url,what)
accept(3,'n4434132014','Osaka Shinsekai Post Office by Ebisucho Station exit 3, Osaka',
 ['12','Hungry Osaka, Shinsekai food walk','新世界 食べ歩きツアー','Five-stop tasting walk','At five stops in Shinsekai you can compare fried skewers, octopus dumplings and other local dishes. The guide tells the story of the district between tastings.','Meet outside Osaka Shinsekai Post Office by Ebisucho exit 3. Allow three hours, check dietary restrictions in advance and plan to finish at Dobutsuen-mae.'],
 'A dedicated three-hour program with a fixed start, specified end, five different kinds of food stop and neighborhood commentary. Other overlapping food walks would repeat too much.',
 'The operator specifies the post office immediately outside Ebisucho Station exit 3. The pin marks the exit for the meeting place.')
accept(31,'n14137193732','Vie de France by Hanshin Noda Station, Ohiraki, Fukushima Ward, Osaka',
 ['21','Cooking with Yayo in Noda','野田 お好み焼き料理教室','Osaka cooking lesson','A small class prepares Osaka-style okonomiyaki, the rolled omelet called dashimaki tamago and miso soup before sitting down to the meal.','Meet by Vie de France outside Hanshin Noda or Nodahanshin subway exit 4. JR Noda is a different station. Confirm the menu for your date.'],
 'The local griddle dish, rolled omelet and home cooking lesson distinguish the class from sushi and bento studios. The stable public pickup point avoids exposing a home address.',
 'The meeting garden is outside Vie de France at Hanshin Noda. The bakery pin is next to the correct station.')
p=Q(c);h=p.d['d13563408'];ground=next(o for o in h['obs']if o['key']=='d13563408')
accept(40,(h['lat'],h['lon'],ground['url']),'BAC Osaka, 2F, Fuji Building, 3-5-28 Minamisenba, Chuo Ward, Osaka',
 ['21','BAC Osaka knife finishing','BAC Osaka 南船場','Sharpening and engraving','Fit a personalized magnolia handle and learn to sharpen and engrave a small Japanese kitchen knife. The class starts with a blade that has already been made.','Book the sharpening class on the second floor above the rice-ball shop. A small knife is included. Check transport rules for your journey home.'],
 'The detailed course has its own review pair. Two listings for the shop below agree on the precise building. Its food ratings and the supplier’s other classes have no bearing on this course.',
 'The workshop is on the second floor at 3-5-28. Its own directions identify the rice-ball shop downstairs. Both listings for the ground floor locate the same building.')
review('os',"""1,2 The precise Shinsekai stop sequence, district commentary and two station names make the Hungry Osaka walk a stronger choice among similar food circuits.
5,15 The selected sumo program at Hirakuza has a more clearly established venue and recurring ticket calendar.
7=w13061508 The East Shinsaibashi sushi classroom is already covered. Preserve its own visitor ratings.
8,13 The introductions to bars and food stalls overlap the selected tasting walk. The latter has a clearer set of dishes and neighborhood focus.
14,16 Different activities in the sushi studio. The short lessons can be repeated in other cities.
17=t25427799 The tea ceremony address needs reconciliation across the shop and booking pages.
22=t27736952 The listed training hall already has a separate entry at the exact venue.
25 A second chopstick class at an existing studio. Little additional payoff beside the ramen class.
27 A further sushi course with limited differentiation from the selected sushi studio.
30 The trip covers heritage stops that are already accessible independently. The more focused street art ride has a stronger case.
32=w1073577 Another course at Sakura Cook. Keep its bento program as the focus.
37=t4430157 Another bicycle tour by the selected operator. The street art route supplies a distinct theme.
39 The seller gives a ticket exchange point and a separate dock. The Glico sign is being replaced. Neither the physical boat operator nor the exact correspondence with other cruises is confirmed.
41 This listing sells entrance to a performance. We could not isolate feedback for a sustained program at this venue.""")
a=Edition('os')
a.pins.update({v[0]:(float(v[1]),float(v[2]))for v in rows('staging/os.pins.tsv')})
a.discovery([['E','BAC Osaka workshop floor','https://bub-activitycenter.com/osaka/','2026-12-28','The venue places the workshop on the second floor at 3-5-28 Minamisenba. The participation total on its homepage covers a range of crafts. Only the specific sharpening class contributes ratings.','v5524798P22']])
a.legs2("""From blades to tea bowls|Reserve a session in Minamisenba. From the knife studio head west into the Shinsaibashi arcade and allow time to compare the upper floors at Parco. Finish across Midosuji with tea served in a handmade bowl.|v5524798P22 w870 w1340588 w895473""")
