from screen import *
visits=[]
def add(id,title,native,loc,reason,bar,links):
 key='sh-'+id
 x=d[key] if id!='walk' else d['sh-w126562']
 lat,lon=map(float,(x['Latitude'],x['Longitude']))
 category=x['Category'] if id!='walk' else 'Areas'
 assert id=='walk' or key in ranking and key not in p
 sources=[]
 for text,slug in links:
  if slug.startswith('https'):link=slug
  elif slug.startswith('G'):link=r['sh-'+slug]['URL']
  else:link=json.loads((base/'links.json').read_text())[slug]
  sources.append((text,link))
 visits.append(dict(i=len(visits)+1,key=key,title=title,native=native,loc=loc,reason=reason,bar=bar,category=category,lat=lat,lon=lon,sources=sources))
add('walk','West Bund riverside walk','徐汇滨江 · 西岸','Xuhui · Start outside Long Museum West Bund, 3398 Longteng Avenue',
'Walk south towards Gate M with the Huangpu on your left. Old industrial structures, public art, cyclists and riverside galleries share this stretch. It works even if you never buy a museum ticket.',
'Neither the ranked places nor the suggested walks cover this stretch. English and Chinese sources describe this riverfront, but the walk had no confirmed listing of its own. Ratings for the museums cannot be assigned to it.',
[('SmartShanghai walking route','fotoguide'),('The Travel Intern, stop 23','footroute'),('Local reporting on the riverfront','G753')])
add('t7885820','Speak Low','Speak Low · 复兴中路','Huangpu · 579 Middle Fuxing Road',
'Find the entrance inside OCHO, a bar tools shop. The second-floor cocktail bar and quieter whisky-focused room upstairs make it possible to try two sides of Shingo Gokan’s Shanghai bar in one evening.',
'Both ratings were strong. The larger listing was 15 reviews short of the 200 required for Food & Drink on the standard path. Even counting agreement between platforms left the same volume requirement.',
[('SG Group','sgspeak'),('Nomfluence’s 2026 guide','nomf'),('The 50 Discovery','speak')])
add('t15698065','Taian Table','泰安门','Changning · Building 1, 161 Lane 465, Zhenning Road',
'The chefs work inside a small ring of counter seats and introduce a seasonal tasting menu as they cook. The 2026 Michelin Guide awards it three stars. This is a high-budget choice for someone planning a trip around food.',
'The matched Tripadvisor listing had 20 reviews. I also confirmed a separate Ctrip record at this address with 4.4 from 23. Neither gets close to the 120 required even on the exceptional path. Check the deposit and cancellation terms.',
[('Michelin Guide','https://guide.michelin.com/en/shanghai-municipality/shanghai/restaurant/taian-table'),('Restaurant FAQ','taianfaq'),('Ctrip branch check','taianct'),('SmartShanghai','taianlocal')])
add('c79077098','West Bund Museum','西岸美术馆','Xuhui · 2600 Longteng Avenue',
'The Centre Pompidou partnership brings major modern and contemporary art to the riverfront. The museum lists Imagine Reality, drawn from the Pompidou collection, through 14 May 2028. Choose this stop for the exhibitions on the day you visit.',
'The leading and combined ratings both met the standard. The count stopped four short of 150. The Long Museum and West Bund Art Center are separate venues.',
[('Exhibition calendar','wbmexhibition'),('Museum directions','wbmvisit'),('Centre Pompidou partnership','wbmproject')])
add('d3276134','Soong Ching-ling Memorial Residence','上海宋庆龄故居','Xuhui · 1843 Middle Huaihai Road',
'Just off the Wukang Road walk, the preserved rooms, correspondence and photographs show how a family home became a place for affairs of state. This gives the neighborhood a historical interior the street walk cannot provide.',
'The two ratings cleared the agreement levels. The listings needed 150 and 100 reviews respectively. They had 140 and 94. This is her later Shanghai home, separate from the Sun Yat-sen residence on Sinan Road.',
[('Official museum','soong'),('Visiting information','hours'),('SmartShanghai historic houses','G710')])
add('c18176885','Xing Guang Camera Market','星光摄影器材城','Huangpu · Luban Road at Xietu Road',
'Start with new equipment in Building A, then browse Building C for vintage lenses and Chinese-made Seagull and Phoenix cameras. This is one of the clearest cases for a specialist shopping detour.',
'The Ctrip listing was six reviews below the 100 required for an exceptionally well-rated shop. Ctrip displays this record among nearby shops. A later directory check showed Google at 4.4 from 63. The market spans more than one street number.',
[('SmartShanghai market visit','xing'),('AFAR shopping guide','G065'),('Google via Wanderlog','xglisting')])
add('w126521','1933 Old Millfun','1933老场坊','Hongkou · 10 Shajing Road',
'Follow the concrete ramps and bridges through a former slaughterhouse. The unusual layout once separated flows of workers and livestock. Its interior circulation is the attraction. The retail tenants are secondary.',
'Both platforms had hundreds of reviews. The combined rating of 4.202 just cleared the 4.20 agreement floor. Tripadvisor was one tenth below the required 4.2 on each platform. A directory page also showed Google at 4.4 from 314. That reading still misses the combined standard.',
[('Architecture and access','millfun'),('Culture Trip','G247'),('Google via Wanderlog','w126521')])
add('t2178839','The Jazz Bar at the Peace Hotel','和平饭店爵士酒吧','Huangpu · Ground floor, 20 East Nanjing Road',
'Book an evening set by the Old Jazz Band in the Art Deco hotel on the Bund. The atlas includes the hotel museum and Sunday afternoon tea in the Jasmine Lounge. This is a separate performance in a different room.',
'Tripadvisor places it fourth among 134 Shanghai nightlife listings in the page checked. Its 4.3 missed the standard 4.5 for Experiences. A second listing on the same platform cannot establish independent agreement. Confirm the set time before visiting.',
[('Fairmont’s Jazz Bar','jazz'),('SmartShanghai jazz guide','G617'),('Tripadvisor listing','t2178839')])
add('w4588820','Sihang Warehouse Battle Memorial','上海四行仓库抗战纪念馆','Jing’an · 21 Guangfu Road',
'See the 1937 battle interpreted inside the warehouse where the defenders held out. The surviving site and the museum’s models put the defense of Shanghai in the geography of Suzhou Creek. Combine it with Fotografiska.',
'A high score from a small international sample is a weak measure of local interest. The district identifies this specific museum. Use its address, as one directory gives a different building number. A later directory reading showed 4.8 from 39.',
[('Jing’an district information','sihang'),('SmartShanghai walking route','fotoguide'),('Local address check','sihangvenue')])
add('w119782','Wei Xiang Zhai','味香斋 · 雁荡路店','Huangpu · 14 Yandang Road',
'Go to the original branch for majiang mian, noodles coated in thick sesame sauce with a little chili oil. Order first, then look for a seat. A quick stop near Fuxing Park keeps the time commitment low.',
'The listing has ample reviews but the rating is three tenths below the standard Food & Drink cutoff. The argument here is about one outstanding local dish. Expect a hectic room and shared space.',
[('Nomfluence branch guide','yangwei'),('2026 noodle guide','weixiang'),('Klook food guide','G736')])
add('t33220059','Fotografiska Shanghai','Fotografiska 影像艺术中心','Jing’an · 127 Guangfu Road',
'Check the evening program at this photography museum on Suzhou Creek. Its exhibition Hong Kong Reframed includes original works by Fan Ho and his contemporaries and is listed through 21 February 2027.',
'The atlas had six Tripadvisor reviews and only one publishing family with a direct recommendation. I would add a visit when a show appeals, then recheck the next program before giving the museum a permanent rank.',
[('Museum exhibition','fotoshow'),('Museum hours and tickets','fotomuseum'),('SmartShanghai','fotoguide')])
add('t1979469','Duolun Road','多伦路文化名人街','Hongkou · Duolun Road at North Sichuan Road',
'Look for the memorial to the League of Left-Wing Writers and the Chinese roof of Hongde Church, then continue towards Lu Xun Park. The connection between the writers and the streets they knew is the reason to linger.',
'The street fell short on both rating and quantity. Its strongest case is as an extension to the existing Lu Xun Park visit for readers interested in modern Chinese literature.',
[('Travel China Guide','duolun'),('Fodor’s Shanghai guide','G205')])
add('t1930390','Shikumen Open House Museum','石库门屋里厢博物馆','Huangpu · No. 25, Lane 181, Taicang Road',
'Look inside a furnished Shanghai lane house to see the small rooms, living spaces and objects behind the stone doorways you see on the Xintiandi walk.',
'Six publisher families mention it, but the museum has a modest rating and sits within an already-ranked walk. I would include it as an optional interior stop and check opening hours before making a separate trip.',
[('House museum guide','shikumenguide'),('Culture Trip walk','G301'),('Tripadvisor','shikumenta')])

