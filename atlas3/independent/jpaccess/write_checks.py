"""Specific access and booking risks for the two shortlists, with the note already present in each city considered."""
from inspect_access import *
from notice import pages
from datetime import date
src=pages()
out=[];seen=set()
cols=next(csv.reader(open('../cnaccess/checks.tsv'),delimiter='\t'))
def add(c,keys,impact,what,do,source,url='',dt='',other=''):
 ids=keys.split()
 for k in ids:
  assert k in short[c]
  assert (c,k)not in seen
  assert k not in already[c]
  seen.add((c,k))
 if source.startswith('G')and source[1:].isdigit():
  a=articles[c][source]
  source+=' '+a['publisher'];dt=a['modified']or a['published'];url=a['url']
 if not url:url=short[c][ids[0]]['site']
 for link in (url,other):
  if link:
   assert link.startswith('https://')and (path(c,link)or ref(link)),(k,link)
 if dt:assert str(date.fromisoformat(dt))==dt
 fields=[c,keys,' / '.join(short[c][k]['native']or short[c][k]['name']for k in ids),impact,what,do,source,url,dt,'2026-12-27',other]
 assert len(cols)==len(fields)
 assert all(not any(x in z for x in ('\t','\n',';')) for z in fields)
 assert len(what)<=244 and len(do)<=169
 out.append(fields)
def ky(*args,**kw):add('ky',*args,**kw)
def osaka(*args,**kw):add('os',*args,**kw)

ky('w28259','Winter closure',
 'Saihoji suspends regular sutra-copying and garden visits from 12 January through 4 March 2027 for maintenance. February’s Zen and Art event is separate.',
 'Apply by the previous day at the latest. Regular visits are for ages 13 and up, with two people per application. The garden path is inaccessible by wheelchair.',
 'Saihokai Association, Saihoji visitor rules',src['moss'],other=src['mossfaq'])
ky('w19783','Partial closure',
 'Nijo Castle closes 29–31 December. Both palaces close 26 December–3 January. Ninomaru also closes on Tuesdays in January, July, August and December, or the next day after a holiday Tuesday.',
 'Plan around Ninomaru’s dates to see the painted rooms. A ticket for the grounds alone will miss them.',
 'Japan Guide, Nijo Castle')
ky('w19787','Holiday closure',
 'Kyoto National Museum closes 28 December 2026 through 1 January 2027. Its next exhibition listings start on 2 January.',
 'Visit from 2 January and confirm the collection rooms on view before selecting a ticket.',
 'Kyoto National Museum',dt='2026-12-02')
ky('w36862','Earlier cutoff',
 'Kifune’s regular winter hours through 30 April 2027 end at 18:00 for the main shrine and water fortunes. The approach lanterns stay lit until 20:00. Amulets and seals finish at 17:00.',
 'Reach the main shrine before 17:00 for the counter. Check the last valley bus before heading uphill, especially over New Year.',
 'Kifune Shrine',src['kifunecanonical'],'2026-12-01')
ky('c10559113','Access limits',
 'December signs prohibit waiting for or following geiko, maiko, district workers or guests on Hanamikoji, and taking photos or video of them without consent. Kosode Koji excludes tourists and guided groups.',
 'Stay on public Hanamikoji toward Kenninji. Skip the private alleys and keep the route clear outside the teahouses.',
 'G233',other=articles['ky']['G285']['url'])
ky('w43164','Works',
 'The Shishinden inside Kyoto Imperial Palace is screened for renovation expected to last about nine years from October 2026. The surrounding Kyoto Gyoen park is separate.',
 'Keep the walk through the park to the Konoe pond and Kujo estate. Choose a different palace interior if the ceremonial hall was the main draw.',
 'Japan Guide, Kyoto Imperial Palace',other='https://kyoto-gosho.kunaicho.go.jp/visit')
ky('w776','Access limits',
 'Fushimi Inari closes its shrine parking lots to private cars from 30 December through 6 January over New Year.',
 'Use the train for the mountain walk and check the special timetable before planning an early or late arrival.',
 'Fushimi Inari Taisha')
ky('w31862','Booking',
 'Chionin’s 31 December 2026 bell ringing admits spectators with advance tickets only. Online places sold out and the on-site sales period ended 24 December. There are no same-day sales.',
 'Use the daytime route to the bell. Only return for the night ringing if you already have a ticket.',
 'G220')
ky('w31860','Last return',
 'Kuramadera’s main hall closes at 16:15 and the last downhill cable car is at 16:25. There is no night cable service for the 31 December 2026 bell.',
 'Allow time to walk down in daylight if you miss the car. Check the Eizan return timetable before attempting an evening visit.',
 'Kuramadera',other=articles['ky']['G220']['url'])
ky('w783 w786','Booking',
 'Kyoto’s official visitor guide gives an online window for Katsura and Shugakuin from 05:00 on the first of the month three months before the visit until 23:59 three days before. Places can sell out.',
 'Apply early for each villa and check the guided tour language. Carry the identity document used for the booking.',
 'G155')
ky('w125675','Booking',
 'The Kyoto State Guest House online deadline is noon the previous day. Its announced maintenance closure runs through 4 January 2027.',
 'Use the public tour calendar before applying. Allow for state events and take identification.',
 'G155',other='https://www.geihinkan.go.jp/kyoto/kyoto_important_news/closure-for-annual-maintenance/')
ky('w125612','Timed access',
 'The city lists advance reservations for Murin-an from 30 days before the visit until one hour before entry. The garden closes 29–31 December 2026.',
 'Reserve a garden admission time before traveling to the villa. On 1 January the garden reopens at 09:00.',
 'G155',other='https://murin-an.jp/')
ky('c89516','Winter season',
 'Kyoto’s official guide lists January and February as winter downtime. The operator releases individual web tickets at midnight one calendar month before the travel date.',
 'Check the operating day before booking a return from Kameoka. Do not rely on same-day seats.',
 'G155',other='https://www.sagano-kanko.co.jp/en/faq/')
ky('w857236','Earlier cutoff',
 'The Aritsugu Nishiki shop stops new sales at 16:30, half an hour before closing. Its regular closures include Wednesdays, 1–4 January and 31 January for inventory.',
 'Reach 219 Kajiyacho well before 16:30 to compare knives or discuss sharpening. Check seasonal exceptions before the market walk.',
 'Aritsugu Nishiki',other='https://aritsugu.co.jp/')
ky('w377002','Separate hours',
 'Smart Coffee’s ground-floor café closes 1–3 January 2027 and resumes at 08:00 on 4 January. Upstairs lunch normally runs 11:00–14:30 and closes Tuesdays.',
 'For the Nishiki walk, use the ground floor for coffee and sweets. Verify the separate lunch schedule before going upstairs.',
 'Smart Coffee Teramachi',other='https://www.smartcoffee.jp/lunch')
ky('w114915','Holiday closure',
 'Ichihara Heibei closes at 16:00 on 31 December and reopens at 10:00 on 4 January 2027.',
 'Shop for chopsticks earlier on New Year’s Eve or wait until 4 January. The shipping deadline on the same notice is different.',
 'Ichihara Heibei',src['stick'],'2026-12-26')
ky('w368965','Earlier cutoff',
 'Ippodo Kyoto’s shop and Kaboku tearoom close on the second Wednesday each month. The tearoom takes last orders at 16:30, before the 17:00 closing time.',
 'Arrive well before 16:30 if you want to brew tea at a table before choosing a tin.',
 'Ippodo Tea Kyoto')
ky('t33042676','Closure and booking',
 'CHOYA Kyoto Sanjo accepts reservations six months ahead and closes 30 December–3 January. The Sanjo branch does not accept bookings with a bottle brought from home.',
 'Reserve the Sanjo workshop at 87 Nakajimacho. Check the branch and the bottle options before booking.',
 'CHOYA Kyoto Sanjo')
ky('v201302P1','Closure and booking',
 'Yamamoto’s Roketsu studio closes 30 December through 4 January 2027 and lists regular business on 5 January. A November notice reported an interruption to class bookings.',
 'Confirm a place on the M course before going to Nishikyogoku. Published shop hours alone do not guarantee a class.',
 'Roketsu Dyeing Studio Yamamoto',src['rok'],'2026-12-09',src['rokupdate'])
ky('d16530439','Access limits',
 'teamLab Biovortex Kyoto requires at least one adult aged 18 or older for each three children of primary-school age or younger. Free entrants aged three or under count toward the limit.',
 'Count infants when deciding how many adults the group needs before you pay for timed tickets.',
 'teamLab Biovortex Kyoto')
ky('t6433641','Access limits',
 'At Camellia Flower Teahouse, shared tea sessions start at age six. Private sessions admit children from age four. Ages three and younger cannot attend at this address.',
 'Book a private session for ages four or five. Check the booking says Flower Teahouse because the Annex has separate rules.',
 'Tea Ceremony Camellia, Flower Teahouse')
osaka('w37111','Separate hours',
 'Doguyasuji has individual shop holidays. Sakai Ichimonji Mitsuhide reopens 3 January 2027 and Tojiro Knife Gallery reopens 6 January. The Design Pocket model-food shop lists no break.',
 'Visit from 6 January to compare both knife stores. On a holiday walk, check each shop against the association’s dated list.',
 'Sennichimae Doguyasuji shopping street association',src['dogu'],'2026-12-15')
osaka('w4728734','Holiday closure',
 'The Doguyasuji association lists 30 December as U-Arts’ final day of 2026 and 4 January 2027 as the reopening.',
 'Save the paper and ink stop for 4 January onward. Find the second-floor shop at 9-12 Namba Sennichimae.',
 'Sennichimae Doguyasuji shopping street association',src['dogu'],'2026-12-15','https://www.u-arts.jp/')
osaka('w436588','Earlier cutoff',
 'Shabuchin Namba Sennichimae ends service after lunch on 31 December. It reopens on 3 January 2027 at 11:00.',
 'Plan lunch on the last day of the year. The street association’s entry names the Namba Sennichimae branch specifically.',
 'Sennichimae Doguyasuji shopping street association',src['dogu'],'2026-12-15')
osaka('w1073957','Holiday closure',
 'Gokan Kitahama stops salon orders at 17:00 and closes the shop at 18:00 on 31 December. Both floors close 1–3 January and resume 4 January 2027.',
 'For tea with the rice-flour roll cake, arrive before the upstairs cutoff. Takeaway has a later closing time.',
 'Gokan Kitahama main shop',src['cake'],'2026-12-11')
osaka('w1010482','Holiday closure',
 'Mel Coffee Roasters at 1-20-4 Shinmachi closes 28 December and 31 December–4 January. It opens 29–30 December and resumes normally 5 January 2027.',
 'Use the first address on the notice. The Grand Green outlet and the other Shinmachi address have their own schedules.',
 'Mel Coffee Roasters, Shinmachi',src['coffee'],'2026-12-18')
osaka('w2611680','Holiday closure',
 'The Grand Front Osaka branch of Kindai Fisheries Lab lists 31 December and 1 January as its year-end closure.',
 'Choose another date for this meal and check availability at the North Building’s sixth-floor restaurant.',
 'Kindai Fisheries Lab Grand Front Osaka')
osaka('d5888445','Earlier cutoff',
 'Wanaka Sennichimae closes at 19:00 on 31 December. Its main shop lists 09:30–21:00 for 1–3 January 2027. The Kuromon and Amerikamura shops close 1 January.',
 'For a New Year’s Day stop, use the 11-19 Namba Sennichimae counter. Check the branch heading on the holiday schedule.',
 'Takoyaki Doraku Wanaka','https://www.takoyaki-wanaka.com/','2026-12-22')
osaka('w19834','Partial closure',
 'The castle tower museum observes a 28 December–1 January closure. The park and moat walk have separate access.',
 'Walk the outer stonework and gates during the break. Plan the tower exhibits and eighth-floor view for another day.',
 'G420',other='https://www.osakacastle.net/')
with open('checks.tsv','w')as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n')
 w.writerow(cols);w.writerows(out)
print('Saved',len(out),'notes for',len(seen),'individual visits.',Counter(q[0]for q in out))
