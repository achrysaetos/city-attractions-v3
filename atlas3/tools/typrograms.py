from holiday import *
from program import exact,require,review,add
c='ty'
def offer(i,where,addr,copy,why,pin):
 add(c,i,where,addr,copy.split('|'),why,exact(c,i)[1]['source'],pin)
def supplements():
 a=Edition('ty')
 q=apply(a,{'kk538436','kl47399','kl122869'},'ty.tsv',notes={'kl47399':'The class marker is on the Kaminarimon side close to subway exit 4. Use the studio name on your booking for the door.','kk538436':'The workshop address at 2-8-4 Hanakawado places reception on the second floor of the Ichihara Shoten building.'})
 g=rx('raw/gsi/ty-orinami.json')
 a.discovery([['E','Orinami workshop address',g['url'],g['date'],'The address register places 2-8-4 within ten metres of the workshop marker in Hanakawado.','kk538436']])
 a.put('address','kl47399|Sokichi, Kaminarimon 2-chome by Asakusa exit 4, Taito City, Tokyo','kk538436|Ichihara Shoten Building 2F, 2-8-4 Hanakawado, Taito City, Tokyo')
 a.put('reject','kl122869|The temari menu differs from the selected nigiri lesson. The class score covers both styles together. The other menu closely resembles the Asakusa visit.')
 a.present("""kl47399|E|21|Sokichi Edo kiriko workshop|創吉 江戸切子体験|Cut glass|With an instructor at the cutting wheel, work a design into the base and side of a glass. The cut surfaces catch the light differently as you turn it.|Book ahead and look for Sokichi near Asakusa exit 4. The class takes ages nine and up. Leave room for the boxed glass in your bag.|-|A repeated lesson in a local decorative tradition. The direct class rating just clears the audience minimum, so the shop’s reputation plays no part in admission.
kk538436|E|21|Orinami Asakusa|手織り体験工房 Orinami 浅草店|Weaving a charm pouch|Choose colors for a small loom, weave an omamori pouch and finish it with a written wish and a knot. A child can work alongside an adult.|Find reception on the second floor in Hanakawado five minutes before the session. This is an independent craft studio. It has no role in issuing temple amulets.|-|Choosing thread and weaving a personal pouch provide a tangible skill and an accessible joint project for a family. The program has its own reviews.""")
def programs():
 offer(2,'gsi-ty-aoki','AOKI Shinjuku West, 1-8-5 Nishishinjuku, Shinjuku City, Tokyo',
 '12|Shinjuku four-stop food walk|新宿 食べ歩きツアー|Dinner across three districts|A guide takes a small group through Omoide Yokocho, Kabukicho and Golden Gai. Four stops divide dinner into 13 dishes, with a little neighborhood history between them.|Meet by the blue AOKI sign at the west side of Shinjuku Station. Confirm food restrictions and the day’s meeting message before leaving.',
 'A fixed public start and an unusually large audience for one defined program. The shared meal at four addresses provides help ordering in a district of small establishments.','')
 offer(57,'gsi-ty-kaguwa','Asakusa Kaguwa, 1-12-10 Asakusa, Taito City, Tokyo',
 '21|Asakusa Kaguwa|浅草香和|Dance cabaret|A one-hour stage revue brings a lion dance, sword choreography and quick changes of costume into a small theatre on a covered Asakusa street.|Look for the theatre in the shopping arcade. Check the curtain time as well as the doors. The booking allows a separate hour before the show for drinks.',
 'This named cabaret and the building listing have different audiences. Only the show program clears the bar. Its mix of dance and staged action is accessible across languages.','')
 for q in csv.DictReader((ROOT/'independent/nomap/supplemental.tsv').open(),delimiter='\t'):
  if q['city']!='ty':continue
  i=int(q['lead'][1:])
  if i not in (60,63,65,66):continue
  key,d,owner,r,n,_=exact(c,i)
  assert key==q['key']and r==float(q['stars']) and n==int(q['reviews'])
  lines={
 60:('21|Daruma Jeans Harajuku|ダルマジーンズ 原宿|Japanese denim workshop|Start with a pair of Japanese jeans and put together a finish from a patch, six rivets and a button. Staff guide the hardware work and take care of the hem.|Reserve the workshop in the Harajuku TW Building on the fourth floor. Check the size range first. Selvedge fabric and some patches cost extra.','A hands-on role beyond choosing a standard pair. The precise program and location establish a reason to spend time with Japanese denim in Harajuku.'),
 63:('21|Pixel Lab Tokyo|秋葉原 ゲーム機カスタム体験|Handheld console workshop|Open up a handheld game console and fit a different shell and parts at a small-group workshop in Akihabara. Models include the Game Boy Advance and SP.|Meet the guide at Rensei Park. Before paying, confirm the model and who provides the console. The listing gives conflicting instructions. Cartridges cost extra.','A repair bench and hardware tuition give the electronics district a purpose beyond shopping. The park marks the meeting place. The customer must clarify which hardware is supplied.'),
 65:('21|West Tokyo by bike with DIG Tokyo Tours|高円寺発 サイクリング|Neighborhood ride and lunch|Ride residential streets and riverside paths west of Shinjuku. The guide folds in a neighborhood lunch stop and two street snacks from established vendors.|Meet just outside the JR ticket gates inside Koenji Station, before taking either street exit. Check the bicycle size and dietary options when booking.','The route reaches streets away from the sightseeing circuit with a local guide, independent vendors and a clear JR meeting point.'),
 66:('21|Watashino Asakusa|わたしの 浅草 和紙づくり|Washi papermaking|Work with wet fibers to form Japanese paper by hand. This small upstairs studio lets you try the process behind the sheets on sale in stationery shops.|Find the white corner building at 1-32-11 Asakusa and go up to the second floor. The studio supplies an apron. Check accessibility before booking.','Making a sheet by hand is distinct from the paper shops and the wood or textile workshops. The course and address have direct support.')}
  card,reason=lines[i]
  offer(i,(float(q['lat']),float(q['lon']),q['pin_url']),q['address'],card,reason,q['pin_note'])
if __name__=='__main__':supplements();programs()
if __name__=='__main__':
 review('ty',"""3,16,29,44,45,54 The former wrestlers at Ryogoku cover techniques, balance and a chance to enter the ring. Another meal or seating package adds little. Several of these sales pages also omit the actual meeting place.
4,21 The Asakusa studio already has a strong hands-on class with the same wood, blades and finishing process.
5=w6773559 The combination of rolls and nigiri is already present at this address.
7 The food walks cover much the same lanes. The provider warns that the initial meeting can move. A comparable guided dinner has a fixed start.
8,13,15 The temple, outer market, shrine, bluefin bowl and specialist sushi counter can be visited on one self-guided route. These guided tastings have less additional value than navigating the four Shinjuku evening stops.
11=d21490695,23=d21490695 The two programs share the Tosei Building studio. Its selected visit is the chopstick workshop. A second choice of project does not establish another destination.
18,32 Sushi preparation here is close to the selected lesson in Asakusa, and the market is already covered in detail.
20,61,71 The tea introductions compete with a tea and kimono experience at a dedicated Asakusa studio. The specific method and room at that studio make a stronger case.
26,64 A full ramen course at Baba in Meguro has its own rating. YUCa’s home kitchen already pairs ramen and dumplings, with a stronger record for the same menu. Do not transfer the Minamiaoyama listing to the new Baba kitchen.
27,41 The chain offers similar coin projects in multiple cities. The selected Sangenjaya workshop provides a more sustained introduction to metalworking.
28 The guided ride from Koenji is a stronger opportunity to visit shops and riverside paths outside the central sightseeing circuit.
37=t11770293 The named ramen and gyoza class at YUCa’s kitchen confirms the existing visit.
38=t32854602 The Asakusa knife workshop already features in the list. The other class operator in Osaka is reviewed in that city.
39=w476310 The Asakusa program already has a dedicated entry.
42 This tournament package spans several cities. Keep the Ryogoku arena separately on its own audience and schedule.
46,67 The guided shop and home dishes add value, but the two selected kitchens already offer detailed practice over several dishes. The private kitchen or the seasonal kaiseki lesson are more distinctive destinations.
55=d15715427 The comedy bar is already in the list.
58 The Kiba fitting involves choosing a vintage kimono. A second shop can be substituted and the course does not establish a full sewing lesson.
69 Ryogoku sumo and the Asakusa ninja experience offer more distinctive hands-on time. The broader museum has multiple activities.
70=w4911655 The seasonal wagyu menu is the visit already covered at Cooking Sun Tokyo.""")
