"""Investigate new places with separately labelled Google review cards.
Do not combine another Google listing with this one or use editorial stars.
"""
from siteedit import *
import csv
p=ROOT/'books/sg/match/widgets.csv'
a=Edition('sg')
ds={'g'+r['src'][1:]+r['card'].zfill(2):r for r in csv.DictReader(p.open(encoding='utf-8-sig')) if r['src']}
use=[
 ('g22601','F','n13122055049','','The café in Chinese Garden beside Cloud Pagoda.'),
 ('g22901','A','w229630326','','Parkland Green precinct in East Coast Park.'),
 ('g22903','E','w116577103','','Skatepark by the coast.'),
 ('g22909','E','w427934673','','Marine Cove complex, near the playground.'),
 ('g22914','F','n1767392066','','Seafront bistro by the watersports centre.'),
 ('g22916','S','n6515291311','','Start at the Bedok Jetty sign on the park path.'),
 ('g25804','R','w41913930','','Queensway Shopping Centre, unit 02-44D.'),
 ('g25815','E','w41913930','','Queensway Shopping Centre, level three.'),
 ('g26908','S','w178436852','t13147635','Exterior of the multicoloured house on Kerbau Road.')]
adds=[]
for k,g,osm,joint,note in use:
 v=ds[k]
 assert v['title']and v['url'].startswith('https://thesmartlocal.com/')and v['date']=='2026-12-27'
 o=next(z for z in a.poi if z[0]==osm)
 url='https://www.openstreetmap.org/'+{'w':'way','n':'node'}[osm[0]]+'/'+osm[1:]
 a.put('pins',[joint or k,o[1],o[2],url,note])
 a.put('types',[joint or k,g])
 adds.append(dict(key=k,name=v['title'],source='Google via TheSmartLocal',platform='g',kind='r' if g=='F'else's',r=float(v['r']),v=int(v['v']),addr=v['address'],lat=None,lon=None,cat=[],url=v['url'],date=v['date'],joint=joint or k,website=v['web']))
a.append(adds)
a.put('types',['w5455961','E'])
a.put('reject',
 ['g22901','The dining and recreation cluster at Parkland Green is useful on the way through the park, with little to distinguish it as an area walk.'],
 ['g22909','Families have more rewarding outdoor playground options in the large hills at Admiralty Park and the water gardens by Marina Bay.'],
 ['g25804','A specialist racket supplier inside a sports mall has limited value as a shopping trip without a specific equipment need.'],
 ['g25815','The studio is approachable for beginners. Similar painting sessions are common elsewhere, and collection can take two to three weeks.'])
a.discovery([
 'E|PotteryPlease!|https://www.potterypleasee.com/pages/frequently-asked-questions|2026-12-27|The studio specifies a two to three week wait for collection after glazing and firing. This is a significant drawback on a short trip.|g25815',
 'S|Bedok Jetty|https://www.nparks.gov.sg/visit/parks/park-detail/east-coast-park|2026-12-26|The park lists work in the water west of the jetty from January 2027 and some local footpath and beach closures. Check the current route and follow diversions.|g22916',
 'S|Bedok Jetty|https://theculturetrip.com/asia/singapore/articles/spectacular-places-to-go-cycling-in-singapore|2026-12-27|The East Coast outing includes a stop at this fishing pier. The separate park and lagoon ratings are not used.|g22916',
 'S|Bedok Jetty|https://thesmartlocal.com/read/east-coast-park-guide/|2026-12-27|A local account of shore fishing and sunrise views on the jetty. The separate Google panel for the jetty reports 4.6 from 1,221 reviews.|g22916',
 'F|Eden Café at Chinese Garden|https://edencafe.sg/|2026-12-27|The café lists its Jurong branch at 70B Yuan Ching Road, unit 01-04, separately from the Bedok outlet. It identifies the kitchen as halal certified.|g22601'])

a.present("""g22916|S|21|Bedok Jetty|-|Fishing pier|At first light the pier leads out past the beach to a line of anglers with the ships of the Singapore Strait behind them.|Walk east from East Coast Lagoon Food Village and turn out to sea at the jetty sign. Leave room behind anglers for their casts.|https://www.nparks.gov.sg/visit/parks/park-detail/east-coast-park|Sampling unresolved sights revealed an exact, separately rated fishing pier. Watching the dawn fishing scene far out over the water is a specific reason to visit beyond the beach and cycling paths.
g22601|F|21|Eden Café at Chinese Garden|-|Singaporean brunch|The kitchen beside Cloud Pagoda serves har cheong gai, chicken fried with prawn paste, over waffles with maple syrup and chilli.|Share the waffles at unit 01-04, 70B Yuan Ching Road, or try the rendang beef burger with achar. Use the Jurong branch for the garden walk.|https://edencafe.sg/|Three guides identified the café at Cloud Pagoda. The named Chinese Garden rating panel, café site, map and local brunch menu resolve the location and a specific dish. Orchard Road’s Eden Restaurant and the reservoir branch are different visits.""")
a.discovery(['F|Chinese Garden menu at Eden Café|https://edencafe.sg/?eden_view_pdf=menu|2026-12-27|The Chinese Garden menu lists a rendang beef burger with achar and Singaporean har cheong gai waffles with prawn-paste chicken, maple syrup and chilli.|g22601'])
a.legs2("""A ride to the lagoon|Check bike returns before leaving Marine Cove and follow the coast east. Stop at the lagoon stalls for stingray with sambal. Continue east to the jetty sign and walk out over the water, leaving space for the fishing lines. Follow any temporary diversions.|w60561 w75245 g22916
Across the lake at Jurong|Enter from Chinese Garden MRT. At Cloud Pagoda stop for har cheong gai waffles before visiting the bonsai collection. Use a public crossing to reach the western shore and turn south for the Grasslands and the red railings of Rasau Walk.|g22601 w212736 w979134""")
a.permits("""g22916|Offshore works|https://www.nparks.gov.sg/visit/parks/park-detail/east-coast-park|Work in the water west of the jetty is scheduled from January 2027. Check the park notices for the current path and beach diversions.""")

