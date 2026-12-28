"""Prepare optional import rows and verify keys in the raw snapshots."""
from scan import *
def table(name, lines, cols, preserve=False):
 p=B/name
 if type(lines)==str:lines=[s.split('|')for s in lines.strip().splitlines()]
 if preserve and p.exists():
  keep=[r for r in csv.reader(p.open(),delimiter='\t')if r not in lines]
  lines=keep+lines
 with p.open('w',encoding='utf8')as f:
  for v in lines:
   assert len(v)==cols and not any('\t'in str(q)or '\n'in str(q)or'|'in str(q)for q in v),v
   f.write('\t'.join(map(str,v))+'\n')
def out(name,rows):
 (B/name).write_text(json.dumps(rows,ensure_ascii=False,indent=1)+'\n')
ct_identified={
 'ky':{'w114943':'c17195030','t1172529':'c15019569','d2390164':'c17195514','w115749':'c17195524','w431805':'c19861580','w114939':'c17195299','w905255':'c15019630','w401381':'c17195366','w432337':'c134320581'},
 'os':{'w1073517':'c10562733','w409198':'c17739135','d5888445':'c19770759','w2611680':'c17740332','w1010482':'c129394494','w3595516':'c68799550','w26968':'c27547562'}}
for c,pairs in ct_identified.items():
 d=j(B/(c+'.audit.json'))
 lookup={x['key']:x for x in j('candidate/'+c+'.json')}
 ct=[];extra=[];matches=[]
 for k,i in pairs.items():
  x=lookup[k]
  z=d[i]
  assert i[0]=='c'
  raw=j(z['src']);q=next(q for q in raw['rows']if str(q.get('poiId'))==i[1:])
  assert raw['url']==z['lst'] and q['commentScore']==z['r'] and q['commentCount']==z['v']
  assert q['address']==z['addr'] and q['name']==z['name']
  slug='osaka293'if c=='os'else'kyoto430'
  item=dict(key=i,joint=k,kind='r',name=z['name'],native=z['name'],r=z['r'],v=z['v'],cat=['Restaurant'],addr=z['addr'],url='https://you.ctrip.com/yougourmet/restdetail/'+slug+'/'+i[1:]+'.html',listpage=z['lst'],ratingpage=z['lst'],date=z['date'],platform='c',source='Ctrip',foods=q.get('foods')or[],lat=None,lon=None)
  prior=[v for v in x['obs']if v['key']!=i]
  assert not any(p['platform']=='c'for p in prior)
  prev=evaluate(c,'F',prior)
  now=evaluate(c,'F',prior+[item])
  assert now['band'],(k,now)
  matches.append([k,x['name'],x['addr'],i,item['name'],item['addr'],item['r'],item['v'],prev['band']or'Below',now['band'],round(now['q'],6),item['date'],z['src'],item['listpage']])
  (ct if z['v']>=100 else extra).append(item)
 if ct:out(c+'.add.json',ct)
 out(c+'.ct-extra.json',extra)
 table(c+'.ct.tsv',matches,14)
 print(c,len(ct),len(extra))
table('ky.proposals.tsv',"""t7240680|F|21|Saijiki Toshigami|歳時記 年神|Sake pairing|Seven small pours of sake from across Japan accompany seven seasonal dishes. Notice how the choice changes from a clear soup to a dish dressed with vinegar.|Ask for the sake pairing at lunch or dinner. Solo diners can book. Reserve by 10 pm the previous day. Closed Mondays.|https://kyotowashoku-toshigami.com/en/course/|A directory record now matches the Tripadvisor address at 6 Tsukimicho. Matching a different sake to every course gives a more focused comparison than an izakaya meal or a formal kaiseki dinner.""",10,True)
table('ky.pins.tsv',"""t7240680|35.0018034|135.7773613|https://kyotowashoku-toshigami.com/en/|Both directory records and the operator give 6 Tsukimicho. The directory coordinates are within 3 m of the Tripadvisor pin.""",5,True)
table('ky.discovery.tsv',"""F|Saijiki Toshigami|https://kyotowashoku-toshigami.com/en/course/|2026-12-28|The signature pairing costs ¥13,200 and matches seven seasonal dishes with seven 50 ml pours from around Japan. A solo booking is possible at lunch or dinner by 10 pm the previous day.|t7240680
F|Saijiki Toshigami|https://kyotowashoku-toshigami.com/en/|2026-12-28|The restaurant at 6 Tsukimicho describes food and sake pairing as its specialty and lists Monday as its day off.|t7240680
F|Katsukura Shijo Higashinotoin|https://www.katsukura.jp/shops/shijotoin/|2026-12-28|The branch page identifies 674 Bantoyacho as the founding restaurant, opened one year before Sanjo Main. The mural at the rear distinguishes the room. The company menu lists the same main cutlets at both locations.|d1478498""",6,True)
table('os.proposals.tsv',"""w1073517|F|21|Honke Shibato|本家柴藤|Osaka eel and rice|The kitchen adjusts the binchotan charcoal for each eel. Its Osaka mamushi hides another layer of grilled eel between layers of rice.|Order Osaka mamushi early in the day. The restaurant recommends reserving the dish as well as the seat after 2 pm. Leave fragrances off.|https://www.shibato.net/ryori.html|An exact Koraibashi address on the Ctrip restaurant list adds an independent rating. A fifteenth-generation kitchen and the local way of layering the rice distinguish this meal from eel skewers and tasting courses.
d5888865|F|21|Genji|ゲンジ|Japanese, Chinese and Western cooking|The changing dinner course crosses cuisines in a single meal. Past dishes include fish cooked in the style of Peking duck and eel risotto with red wine sauce.|Book the dinner course at the Tamadehigashi restaurant. The six or ten dish bento offers a shorter lunch. Usually closed Mondays and Tuesdays.|https://www.genji-1994.com/?mode=f1|The directory record matches the restaurant in GRACE Tezukayama. The changing combinations justify a trip south. The Kitashinchi teppanyaki restaurant with a similar name is separate.
d10308438|F|21|Tonkatsu Katsu Hana|とんかつKATSU華|Pork cutlets|The kitchen rotates five to nine varieties of Japanese pork and rests each fried cutlet to finish cooking in its own heat.|Choose loin or fillet. Taste it plain, then try rock salt and seaweed salt before the two house sauces. Bring cash. Lunch runs Sunday and Monday, dinner Wednesday through Friday.|https://katsuhana.jp/|The earlier comparison favored a Tanimachi shop that has since left the list. This kitchen gives a more specific way to explore pork varieties, residual heat and seasonings.
d10559330|F|21|Green Spot|グリーンスポット|House liqueurs|This fifth-floor garden bar makes over 100 liqueurs and bitters. Japanese pepper, hinoki cypress and shiitake mushrooms are among the ingredients.|Ask for the sansho highball with house pepper liqueur, whisky and soda. Look for floor five of NIPPO Promenade Shinsaibashi. Groups of four or fewer. Closed Tuesdays.|https://www.bar-greenspot.com/sp/|The original comparison favored Bible Club, since removed. A named highball and a collection of unusual Japanese infusions give a specific reason to choose this bar alongside the custom drinks at Nayuta.""",10)
table('os.pins.tsv',"""w1073517|34.69001|135.503755|https://www.shibato.net/|The operator identifies the same Koraibashi 2-5-2 address as the Ctrip and Google listings. Keep the existing restaurant pin.
d5888865|34.623773|135.4945209|https://www.genji-1994.com/|The directory pin matches GRACE Tezukayama 1F, 2-14-4 Tamadehigashi, Nishinari.
d10308438|34.679915|135.506156|https://katsuhana.jp/|The cutlet restaurant gives 2-2-11 Kitakyuhojimachi near Sakaisuji Honmachi exit 10.
d10559330|34.674446|135.502883|https://www.bar-greenspot.com/sp/|The bar confirms the fifth floor of NIPPO Promenade Shinsaibashi at 1-19-8 Higashishinsaibashi.""",5)
table('os.discovery.tsv',"""F|Honke Shibato|https://you.ctrip.com/yougourmet/restaurantlist/osaka293/p3.html|2026-12-26|The Ctrip list identifies 本家 柴藤 at 2-5-2 Koraibashi with 4.8 from 139 ratings, matching the Google and Tripadvisor address. The restaurant list supplies the pair.|w1073517
F|Honke Shibato|https://insideosaka.com/central-osaka-honmachi-and-around/|2026-12-27|Inside Osaka recommends the eel set meals at the long-standing Koraibashi restaurant. This supplied independent context after the additional pair was found.|w1073517
F|Honke Shibato|https://www.shibato.net/ryori.html|2026-12-28|The operator distinguishes Osaka mamushi with eel between the rice layers from kabayaki served separately and ohitsu mamushi served with dashi and seasonings.|w1073517
F|Honke Shibato|https://www.shibato.net/|2026-12-28|The restaurant confirms 2-5-2 Koraibashi, the use of binchotan and a request to avoid scented products. Last orders are at 5 pm or earlier if sold out. Reserving the dish is advised for arrivals from 2 pm. The new year break runs December 31 through January 3.|w1073517
F|Honke Shibato|https://www.shibato.net/about.html|2026-12-28|The family traces the business to river fish merchants. The restaurant is now in its fifteenth generation.|w1073517
F|Dotonbori Imai|https://you.ctrip.com/yougourmet/restaurantlist/osaka293.html|2026-12-26|The main shop at 1-7-22 Dotonbori receives 4.7 from 100 Ctrip ratings. The printed address matches Google and Tripadvisor for the same branch.|w409198
F|Genji|https://www.genji-1994.com/?mode=f1|2026-12-28|The restaurant lists six and ten dish lunch boxes for dining in and a changing ¥9,000 dinner course. A sample menu includes fish cooked in the style of Peking duck, eel risotto in red wine sauce and cabbage rolls in sake lees.|d5888865
F|Genji|https://www.genji-1994.com/|2026-12-28|The restaurant in GRACE Tezukayama lists lunch and dinner. Closed Mondays and Tuesdays except public holidays. The exact rotation interval differs between pages, so the visit note says the menu changes.|d5888865
F|Tonkatsu Katsu Hana|https://katsuhana.jp/|2026-12-28|The kitchen at 2-2-11 Kitakyuhojimachi describes a rotating selection of five to nine Japanese pork varieties, a rest after frying and a tasting sequence with rock salt, seaweed salt and two sauces. One set per diner. Cash only. Lunch Sun and Mon. Dinner Wed to Fri.|d10308438
F|Green Spot|https://www.bar-greenspot.com/sp/|2026-12-28|The operator at 1-19-8 Higashishinsaibashi describes over 100 house liqueurs and bitters with Japanese pepper, cypress and shiitake among the ingredients. Fifth floor. Four guests maximum per group, no smoking, closed Tuesdays.|d10559330
F|Green Spot|https://www.bar-greenspot.com/sp/original_cooktail.html|2026-12-28|The recipe for the house sansho highball combines pepper liqueur, whisky and soda. The bar also lists a smoked apple and chamomile drink.|d10559330""",6)
