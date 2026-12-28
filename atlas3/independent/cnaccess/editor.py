"""Build a concise separate review sheet using only recorded sources. No requests."""
from consult import *
out=[]
def add(c,ids,impact,src,check,action):
 keys=ids.split()
 kept={x['key']:x for x in final(c)}
 records=[pool(c)[k]for k in keys]
 if impact=='Reconsider':
  assert not any(k in kept for k in keys)
  assert all(x['band']=='Standard'and x['state']=='Review'and not x['veto']for x in records)
  assert all(reasons(c)[k]for k in keys)
 else:assert all(k in kept for k in keys)
 if any(k in ac(c)for k in keys):print('Already staged, skip:',c,ids);return
 secondary=''
 if src=='SNHM':
  z=next(r for r in tsv(Path(__file__).with_name('log')/'requests.tsv')if r[2]=='SNHM')
  assert z[4]=='ok'
  source='上海自然博物馆'
  dt,access,url='',z[0][:10],z[3]
  secondary=guide(c)[131]['url']
 elif src==0:
  z=next(z for x,z in notices(c) if x['key']==keys[0])
  source='Saved Ctrip listing'
  dt,access,url='',z['date'],z['url']
 else:
  g=guide(c)[abs(src)]
  dt,access=g['modified']or g['published'],g['retrieved']
  source=g['guide']+' '+g['publisher']
  url=g['url']
  if c=='sz'and src in [695,734]:
   secondary=next(z['url']for x,z in notices(c)if x['key']==keys[0])
  if impact=='Reconsider':
   secondary=records[0]['obs'][0]['url']
  if src==-904:
   source+=' visitor services'
   url=g['otherPages']
   assert url=='https://www.bjp.org.cn/cgzn/ykfw/index.shtml'
 nm=' / '.join(kept.get(k,pool(c)[k])['native']or pool(c)[k]['name']for k in keys)
 assert access and url.startswith('https://')
 out.append((c,ids,nm,impact,check,action,source,url,dt,access,secondary))
add('bj','c75595 c10521079 c15160790','Booking',836,
 'The Palace Museum opens reservations at 20:00 Beijing time seven days ahead for main entry, the Clock and Treasure galleries and exhibitions. Its published policy excludes same-day sales.',
 'Book all needed tickets together with the passport you will carry. Approach Meridian Gate along the moat if you only booked the museum.')
add('bj','w19710','Booking',895,
 'National Museum reservations open daily at 17:00 for a seven-day window. A verified account gets one booking per week for up to five visitors. Cancellations count.',
 'Choose a firm date. Present the original ID and booking confirmation at the North Gate during the assigned slot.')
add('bj','c75609','Access limits',897,
 'Mutianyu admits passport holders directly with the original registered document. The posted limits are towers 1–20 by day and only 10–15 for night sessions.',
 'Take your passport to the ticket gate. Stay in the marked section and verify whether night visits run on your date.')
add('bj','c75599','Partial closure',0,
 'Temple of Heaven park stays open when the Hall of Prayer, Echo Wall and Circular Mound close on Mondays. Public holidays and July 15–August 31 are exceptions.',
 'Plan an ordinary Tuesday through Sunday. Last entry to these sights is 16:30 in low season and 17:30 in high season.')
add('bj','c10558681','Earlier cutoff',0,
 'Simatai lists a 17:00 daytime close. The wall reservation desk outside the water town stops admission at 15:00 and the inside wall gate at 16:10. Clearance starts at 16:30.',
 'Arrive at the outer check-in well before 15:00 for the day climb. Evening access follows a separate schedule.')
add('bj','c75600 c99184','Works',0,
 'The Ming Tombs listing reports extended works in some areas and a temporary closure of the first Dingling exhibition hall. It gives no reopening date.',
 'Check current hall access. Verify the underground chambers separately before treating the whole tomb as closed.')
add('bj','c75601','Lift risk',705,
 'The October 16 report says the Fragrant Hills cableway was suspended for upgrades. It gives no reopening date.',
 'Verify the lift before depending on it. Budget enough time and stamina to walk both ways.')
add('bj','c82454','Reopened',880,
 'Zhengyangmen gate tower reopened on July 27, 2026 with the 巍巍正阳 exhibition. A roof ornament and a model show the original gate and defensive enclosure.',
 'Check current admission for 正阳门城楼 before visiting. The separate 箭楼 across the road has its own access rules.')
add('bj','c75603','Partial closure',0,
 'The ancient building precinct at the Working People’s Cultural Palace, including the Taimiao and Harmony Bell exhibition, closes Mondays except statutory holidays.',
 'Choose another day if you want to enter the temple precinct. The longer park hours apply to the grounds.')
add('bj','c76601','Weekly closure',909,
 'The Ancient Observatory at Jianguomen closes Tuesdays except statutory holidays and stops entry at 16:00. It opens on ordinary Mondays.',
 'Use the Jianguomen schedule for the rooftop instruments. The Planetarium is across town.')
add('bj','c15138998','Earlier cutoff',0,
 'The Garden Museum lists a 17:00 close but both admissions and indoor visits end at 15:30. Outdoor areas close at 16:30.',
 'See the indoor gardens early, then walk the outdoor area before 16:30.')
add('bj','c23124876','Overnight limits',0,
 'The 24-hour Xishan complex lists bathing from 09:00 to 23:59 and Tibetan baths from 10:00 to 23:59. The overnight rest area 北京躺 is marked under maintenance.',
 'Allow a daytime or evening soak. Recheck rest facilities before planning to stay overnight.')
add('bj','c75608','Winter season',0,
 'Longqing Gorge lists January 15–March 14, 2027, 09:30–21:00, for winter visits. On February 5 the listed closing time is 18:00.',
 'Confirm the winter session before travelling to Yanqing, especially in December and early January.')
add('bj','c10758243','Holiday closure',0,
 'Nanshan lists both February 5 and 6, 2027 as closed within the November 28, 2026–February 28, 2027 ski season.',
 'Avoid both holiday dates for skiing. Verify snow conditions before booking transport.')
add('bj','c90785','Holiday closure',0,
 'The Science and Technology Museum lists Lunar New Year’s Eve and days one and two as closed, February 5–7 in 2027. Ordinary Mondays are also closed.',
 'Check the Spring Festival bulletin before booking a family visit or a cinema show.')
add('sh','c76790','Closure and booking','SNHM',
 'The museum confirms Tuesday closure except public holidays, 16:00 last entry and online real-name tickets with ID checks. G131’s Monday closure conflicts with the operator.',
 'Book online for any visit. If using a passport, confirm how to register with the museum at +86 21 6262 0116 and bring the original document.')
add('sh','c75615','Evening limits',0,
 'Yu Garden normally closes Mondays. Its November–April night programme runs Friday–Sunday. Tuesday–Thursday last entry during those months is 16:00.',
 'Book the garden itself for a listed session. Nearby bazaar activity does not guarantee evening garden entry.')
add('sh','c80719','Last return',0,
 'The last listed Maglev leaves Longyang Road at 21:40 and the last train back leaves Pudong Airport at 21:42.',
 'For a round trip, leave Longyang Road much earlier. The last outbound train cannot connect with the return.')
add('sh','c90439','Conflicting hours',0,
 'The Glass Museum calendar closes Mondays and Tuesdays from October 12 to December 31 in a special entry, while a generic line says Tuesdays are open.',
 'Verify a Tuesday slot directly before going to Baoshan or choose Wednesday–Sunday.')
add('sh','t1396508','Timed access',0,
 'The circuit lists ordinary visits Tuesday–Sunday at 10:00, 11:00, 13:00, 14:00, 15:00 and 16:00. The final group enters an hour before closing.',
 'Confirm a specific non-race tour before travelling to Jiading. Avoid Mondays and late walk-ups.')
add('sz','c83264','Wrong destination',397,
 'The Line 8 terminus 溪涌 and the beach 西涌 in Nan’ao both appear as Xichong in English. The metro stops well short of the beach.',
 'Search 西涌沙滩 for the beach and check the onward bus and return timetable. 溪涌 locates the station.')
add('sz','c10558975','Safety',695,
 'Reporting documents a ban on night ascents and barriers across major Wutong trails at night. The gate sign shown and the saved listing disagree on the morning opening hour.',
 'Skip pre-dawn summit attempts. Follow the posted hours on site and allow daylight for the descent.')
add('sz','c75873','Separate hours',734,
 'The Hongfa Temple guide gives 08:00–18:00 within Fairy Lake Botanical Garden. The garden’s broader 06:00–21:30 calendar includes free early and late periods.',
 'Confirm current temple hours and garden admission before taking the shuttle. Aim for the middle of the day.')
add('bj','c84621','Reconsider',-904,
 'Beijing Planetarium at 138 Xizhimenwai offers audio guides in eight languages including English and an exhibit route through the Moon and Meteorite halls. Selected films support synchronized audio. Ctrip 4.5 from 1,667 at capture, weaker secondary scores.',
 'Review as a gallery visit independent of film times. Ask at Hall B about audio rental. Keep it separate from the Ancient Observatory.')
add('bj','c13509255','Reconsider',930,
 'The Garden Expo Park operator outlined an autumn itinerary along Ginkgo Avenue through Beijing, Jiangsu, Fujian and Lingnan gardens. The rating cleared Standard at 4.6 from 3,303.',
 'Consider the regional gardens for fall foliage alongside the existing Garden Museum. Keep their hours separate.')
assert len({(r[0],r[1])for r in out})==len(out)
assert not any(re.search(r'[\t\r\n]',s)for r in out for s in r)
with Path(__file__).with_name('checks.tsv').open('w',encoding='utf-8',newline='')as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n')
 w.writerow('city keys native impact check action source url source_date checked other_url'.split())
 w.writerows(out)
print(len(out),Counter(r[0]for r in out))
