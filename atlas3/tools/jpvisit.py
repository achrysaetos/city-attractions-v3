"""When to go, whom to ask, and changes to the Kyoto walks."""
from siteedit import *
import sys
def visit(c):
 a=Edition(c)
 notices={x[1].split()[0]:x for x in rows('independent/jpaccess/checks.tsv')[1:] if x[0]==c}
 def at(k,title,copy,other=False):
  r=notices.pop(k)
  url=r[10] if other else r[7]
  for key in r[1].split():
   assert key in a.notes
   a.put('access',[key,title,url,copy])
   for url2,words in [(r[7],r[4]),(r[10],r[5])]:
    if url2:a.discovery([[a.notes[key][1],a.notes[key][3],url2,r[9],words,key]])
 if c=='ky':
  at('w28259','Winter suspension','Apply by the previous day for the regular visit, ages 13 and up. It pauses for maintenance from 12 January through 4 March 2027. February’s art program is separate. Gravel and steps limit access.')
  at('w19783','Palaces and grounds','Both palaces close 26 December to 3 January. The grounds close 29–31 December. Ninomaru also closes on Tuesdays in January, July, August and December, or the following day when Tuesday is a holiday.')
  at('w19787','New Year closure','The museum closes 28 December 2026 to 1 January 2027 inclusive. Check the exhibition calendar from 2 January to see which collection rooms will be open.')
  at('w36862','Lanterns after closing','Through 30 April 2027, aim for the amulet and seal counter before 5 pm. The main shrine and water fortunes close at 6 pm. The approach lanterns stay lit until 8 pm. Check exceptions over New Year.')
  at('c10559113','Public streets only','Stay out of private lanes such as Kosode Koji. Never follow or wait for geiko, maiko, guests or staff. Keep entrances clear and ask permission before taking any pictures of people.')
  at('w43164','Restoration at the palace','The Imperial Palace inside the park is a separate visit. Screens cover its Shishinden ceremonial hall during restoration expected to last about nine years from October 2026. The public garden walk stays outside the palace.')
  at('w776','Take the train','From 30 December to 6 January, shrine parking closes to private cars. Check the special train schedule if you plan a very early start or a late return.')
  at('w31862','New Year’s Eve bell','The evening of 31 December 2026 requires an advance ticket. Online places sold out, counter sales ended 24 December and there are no sales on the night. Choose the daytime walk unless you have tickets.')
  at('w31860','Last ride down','The main hall closes at 4.15 pm and the last downhill cable car leaves at 4.25 pm. There is no night cable service for the 31 December 2026 bell. Save daylight for the descent.')
  at('w783','Guided visits','Online reservations open at 5 am on the first day of the month three months before your visit. Apply by three days ahead and check the tour language. Take the same ID to the gate.')
  at('w125675','Book by noon','Online bookings close at noon the previous day. Use the official calendar to check availability after maintenance ends on 4 January 2027.',True)
  at('w125612','Timed entry','Reserve from 30 days to one hour before your visit. The garden closes 29–31 December 2026 and reopens at 9 am on 1 January 2027.')
  at('c89516','Winter break','The regular winter pause covers January and February. Individual web tickets go on sale at midnight in Japan one calendar month before travel. Check service dates before arranging your return from Kameoka.',True)
  at('w857236','Last sales','New sales stop at 4.30 pm. The shop normally closes Wednesdays, 1–4 January and 31 January. Check seasonal exceptions before visiting the market.')
  at('w377002','Two schedules','The downstairs café closes 1–3 January and reopens at 8 am on 4 January 2027. The upstairs lunch room normally runs from 11 am to 2.30 pm and closes on Tuesdays.')
  at('w114915','Holiday hours','The chopstick shop closes at 4 pm on 31 December 2026 and reopens at 10 am on 4 January 2027.')
  at('w368965','Last tea orders','Both shop and Kaboku tearoom close on the second Wednesday of the month. Last orders for tea are at 4.30 pm, half an hour before closing.')
  at('t33042676','Sanjo studio','Reserve up to six months ahead. The workshop closes 30 December through 3 January. For the Sanjo class, choose a bottle at the studio. You cannot bring one from home.')
  at('v201302P1','Confirm a class','The studio lists a break from 30 December through 4 January 2027. A November notice also reported an interruption to bookings. Confirm an M course place before making the trip.')
  at('d16530439','Bringing children','Each group of up to three children of primary school age or younger needs an adult aged 18 or older. Include children of three and under even though they enter free.')
  at('t6433641','Age limits','Book a shared class from age six, or a private class from age four. Younger children cannot attend at this location. Confirm the reservation says Flower Teahouse.')
  a.permits("""t325722|April performances|-|Miyako Odori is scheduled for 1–30 April 2027. With a tea ticket, arrive at least 40 minutes before curtain. Tea starts an hour before the show and is unavailable afterwards.
w783|Guided visits · age limit|https://kyoto-gosho.kunaicho.go.jp/pdf/visit-1A3_ja.pdf|Everyone must have reached junior high school and carry ID. The walk crosses narrow stone bridges without railings. Online places open on the first of the month three months ahead. Apply at least three days early.
w786|Adults only|https://kyoto-gosho.kunaicho.go.jp/pdf/visit-1A4_ja.pdf|Everyone must be at least 18 and carry ID. Online places open at 5 am in Japan on the first day of the month three months before the visit. Apply at least three days ahead.
w125645|Adults only|https://kyoto-gosho.kunaicho.go.jp/pdf/visit-1A2_ja.pdf|This one-hour walk requires ID. Everyone on the tour must be at least 18, including anyone accompanying you.
w792|Pilgrimage trail|https://www.keihan.co.jp/navi/kyoto_tsu/tsu202612.html|A December 2026 notice bars entry to the Omuro mountain pilgrimage route. The walk to Ninnaji’s palace and gardens stays on the temple grounds.
t1384155|No photography|https://travel.rakuten.co.jp/mytrip/ranking/spot-kyoto|Walk the lane quietly and put cameras away. Photography is prohibited on Ishibe Koji.
w400027|New Year break|-|The original Takatsuji shop closes 31 December 2026 and 1 January 2027. Other branches have separate schedules.
w115749|New Year menu|-|Expect a special year-end menu. The restaurant closes 1 January 2027.""")
  a.edit('w410071','The café has an entrance on Gokomachi, a street west of the Teramachi arcade.',tip='Enter from Gokomachi Street at 261 Shikibucho and head upstairs for the three-item set. The café closes 31 December and 1 January, then has two walk-in days.')
  a.edit('c89516','The operator has announced a change of coaches in March 2027. The route and gorge scenery are the enduring reasons to go.',why='The old railway clings to the hillside above the Hozu River. Each bend in the gorge opens another stretch of water and wooded slopes.')
  a.edit('t13846810','Make the minimum drinking age explicit for the guided tasting.',tip='Reserve the 90-minute English tasting at 271-1 Kurumamachi in Fushimi. Drinking is for ages 20 and up. Take the train home.')
  a.edit('w125621','Show the official online priority arrangement separately from the in-person payment rule.',tip='Reserve online for priority, bring a card for cashless entry and avoid the 28 December to 4 January break. The three sake samples are for ages 20 and up.')
  a.more('c10559113|n243798550|Hanamikoji at Shijo, Gion, Higashiyama, Kyoto|Start at the crossing of Shijo and Hanamikoji. The public route heads south from here to Kenninji.')
  a.edit('c10559113','A single public crossing works for the district visit and for the walk from Kenninji. Use Gion’s ratings, with Hanamikoji still identified separately.',tip='From Shijo turn south on Hanamikoji toward Kenninji. If you arrive from the temple, follow the same public road north to the sweet shops on Shijo.')
  a.legs2("""Behind the walls of Gion|From Kodaiji follow Nene no Michi to Ishibe Koji. Put the camera away for the walk through this lane. After Kenninji’s painted dragons, walk north on public Hanamikoji. Turn west on Shijo for chilled kuzukiri at Kagizen.|w43150 t1384155 w787 c10559113 w116737
Gates and garden squares|Compare the checkerboard at Tofukuji with the long diagonal lines at Komyo-in, a separate stop south of the main gardens. Follow the neighborhood streets south to Fushimi Inari. Bring water and allow several hours for the full summit loop.|w31861 d6383719 w776
Beads, cords and paper|Compare chopsticks on the way to Shijo. Follow Shijo east to Teramachi, take the covered arcade north and cross Rokkaku between the bead and cord shops. Continue past Sanjo for coffee and the papers at Kyukyodo.|w114915 w40208 w377002 t8261568
Dyeing by the castle|Reserve breakfast before the castle and allow time for Ninomaru Palace. Compare the cloth at the Shibori Museum with your own stencil work in an afternoon class. Walk southwest to the Sanjo arcade for brown rice waffle cups.|d13528116 w19783 w1813617 j2331153838 w799588
Three views of water|Enter Konchi-in near Nanzenji for the islands made of rocks. Continue east to Tenjuan’s real pond, then to the brick arches of Nanzenji’s aqueduct. The gardens have separate tickets. Allow extra time for the gate climb.|w125618 w115750 w31878
Light on the Katsura|From the south end of Togetsukyo Bridge cross to the north bank and follow the river upstream. Reserve the dye gallery, then a tofu lunch farther along the bank. Leave room between the bookings for the uneven riverside approach.|w19782 w1002609 w35532""")
  a.discovery([[a.notes[k][1],a.notes[k][3],u,'2026-12-27',copy,k]for k,label,u,copy in rows('staging/ky.access.tsv') if k in ('w792','t1384155','w400027','w115749','t325722')])
 if c=='os':
  at('w37111','Holiday openings','Sakai Ichimonji Mitsuhide reopens 3 January 2027 and Tojiro Knife Gallery on 6 January. Design Pocket lists no break. Use the street association’s schedule for each shop.')
  at('w4728734','Holiday closure','U-Arts closes after 30 December and reopens 4 January 2027. Find the second-floor shop at 9-12 Namba Sennichimae.')
  at('w436588','Lunch only on 31 December','The Namba Sennichimae branch closes after lunch on 31 December and reopens at 11 am on 3 January 2027.')
  at('w1073957','Holiday hours','On 31 December the Kitahama salon stops taking orders at 5 pm and the shop closes at 6 pm. Both floors close 1–3 January and reopen 4 January 2027.')
  at('w1010482','Shinmachi hours','The shop at 1-20-4 Shinmachi opens 29–30 December, then closes through 4 January 2027. Other branches follow different schedules.')
  at('w2611680','Year-end break','The Grand Front Osaka branch on the sixth floor of the North Building closes on 31 December 2026 and 1 January 2027.')
  at('d5888445','Sennichimae counter','This main shop closes at 7 pm on 31 December. On 1–3 January it opens from 9 am to 9 pm. The Kuromon and Amerikamura locations close on 1 January.')
  at('w19834','Tower closure','The castle tower museum closes from 28 December through 1 January. The park, gates and moat walk have separate access.')
 assert not notices,notices
if __name__=='__main__':
 for c in sys.argv[1:]:visit(c)
