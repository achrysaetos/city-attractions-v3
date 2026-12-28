"""Press and official notices, separate from popularity evidence."""
from siteedit import *
import sys
def apply(c):
 a=Edition(c)
 files=rows('independent/cnaccess/checks.tsv')[1:]
 opts={x[1].split()[0]:x for x in files if x[0]==c and x[3]!='Reconsider'}
 def tag(k,heading,copy):
  y=opts.pop(k)
  for key in y[1].split():
   assert key in a.notes
   assert y[7].startswith('https://')
   a.put('access',[key,heading,y[7],copy])
   a.discovery([[a.notes[key][1],a.notes[key][3],y[7],y[9],copy,key]])
 if c=='sh':
  tag('c76790','Book ahead · closed Tuesdays','Online tickets and ID checks apply every day. The museum normally closes Tuesdays except public holidays. Last entry is 4 pm. If using a passport, confirm registration with the museum at +86 21 6262 0116.')
  a.edit('c76790','The museum confirms online registration and Tuesday closure. The rule applies on weekdays too.',tip='Book online, bring the original document you registered and enter via Jing’an Sculpture Park. Follow the descending route towards the Chinese fossil displays.',web=next(r[7]for r in files if r[1]=='c76790'))
  tag('c75615','Seasonal evenings','The garden usually closes Mondays. From November through April, evening visits run Friday through Sunday. Last admission on ordinary Tuesdays to Thursdays is 4 pm. The shops outside keep different hours.')
  tag('c80719','Last train back','The last listed Maglev leaves Longyang Road at 9.40 pm. The last return leaves Pudong Airport just two minutes later. For a round trip, take an earlier train out and allow time to change platforms.')
  tag('c90439','Check Tuesday admission','For 12 October to 31 December the calendar lists Monday and Tuesday closures, while the general hours include Tuesdays. Confirm a Tuesday booking directly or visit Wednesday through Sunday.')
  tag('t1396508','Timed visits','The ordinary schedule lists tours at 10 am, 11 am, 1 pm, 2 pm, 3 pm and 4 pm, Tuesday through Sunday. Confirm the tour before going to Jiading, especially around races.')
 elif c=='sz':
  tag('c83264','Two places called Xichong','Search for 西涌沙滩 in Nan’ao. Xichong station on Line 8 is written 溪涌 and is well short of the beach. Check the onward bus and last return before you leave.')
  tag('c10558975','Daylight hike','Night climbs are prohibited. Published morning times differ, so check the entrance sign before starting. Leave enough daylight for the descent.')
  tag('c75873','Temple hours','The temple has shorter hours than the surrounding garden. Aim for the middle of the day and verify admission with the shuttle staff. A free early or late period at the garden may miss the temple.')
 elif c=='bj':
  tag('c75595','Reserve seven days ahead','The Palace Museum releases admission, Treasure Gallery and Clocks Gallery tickets at 8 pm Beijing time seven days ahead. Book each one you need with the ID you will carry. There are no same-day sales.')
  tag('w19710','North Gate · book ahead','Reservations open daily at 5 pm Beijing time for a seven-day window. A verified account can book once a week for up to five people. Cancellations count. Bring your original ID and confirmation to the North Gate.')
  tag('c75609','Tower limits','Bring the original passport you booked with. The posted range runs from towers 1 to 20 by day and 10 to 15 on designated night visits. Check that your session runs and stay on the open section.')
  tag('c75599','Main sights close Mondays','The park stays open. The Hall of Prayer, Echo Wall and Circular Mound usually close Mondays, except on public holidays and from 15 July to 31 August. Last entry to these sights is 4.30 pm in low season and 5.30 pm in high season.')
  tag('c10558681','Outer check-in by 3 pm','For a day climb the desk outside the water town stops admitting visitors at 3 pm. The inner gate closes to new visitors at 4.10 pm, with clearance from 4.30 pm. Evening sessions run separately.')
  tag('c75600','Repairs at Dingling','The Ming Tombs listing reports an extended works period and a temporary closure of Dingling’s first exhibition hall. Check access to the underground chambers separately.')
  tag('c75601','Check the cableway','An October 2026 report gave no reopening date for the cableway after upgrades. Verify service if you need the lift or plan to walk up and down.')
  tag('c82454','Gate tower reopened','The gate tower reopened on 27 July 2026 with an exhibition about the original defences. Check admission to 正阳门城楼. The archery tower across the road has separate access.')
  a.edit('c82454','The July reopening makes an interior visit possible alongside the exterior comparison.',tip='From Qianmen station compare the two rooflines. Check for the 巍巍正阳 exhibition in the gate tower, where a model shows how the two buildings fitted together.')
  tag('c75603','Temple precinct closes Mondays','The halls and Harmony Bell exhibition normally close on Mondays unless it is a statutory holiday. Longer hours at the Working People’s Cultural Palace refer to the grounds.')
  tag('c76601','Closed Tuesdays','The Jianguomen observatory usually opens Mondays, closes Tuesdays except statutory holidays and admits visitors until 4 pm. The Planetarium is a separate venue across town.')
  tag('c15138998','Indoor galleries close at 3.30 pm','Last admission and indoor visits end at 3.30 pm. The outdoor area closes at 4.30 pm. Weekly closures can change in summer.')
  tag('c23124876','Overnight limits','The complex stays open around the clock, but the baths run from 9 am to midnight and the Tibetan baths from 10 am. The 北京躺 rest area is listed under maintenance. Check before planning an overnight stay.')
  tag('c75608','Winter dates','The winter listing runs from 15 January to 14 March 2027, usually 9.30 am to 9 pm. On 5 February it closes at 6 pm. Confirm the session before travelling to Yanqing.')
  tag('c10758243','Ski season closures','The published ski season runs from 28 November 2026 to 28 February 2027. The resort lists 5 and 6 February as closed. Confirm snow conditions before heading to Miyun.')
  tag('c90785','Lunar New Year break','The normal calendar excludes Mondays except public holidays. It also lists Lunar New Year’s Eve and the first two days of the year as closed, 5 to 7 February in 2027. Check the holiday announcement.')
 assert not opts
if __name__=='__main__':
 for c in sys.argv[1:]:apply(c)

