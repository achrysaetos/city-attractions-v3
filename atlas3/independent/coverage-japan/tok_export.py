"""Export the independently checked Ctrip restaurant list matches."""
from tokmatch import *
def table(name, lines, cols):
 if type(lines)==str: lines=[s.split('|')for s in lines.strip().splitlines()]
 with (B/name).open('w',encoding='utf8')as f:
  for v in lines:
   assert len(v)==cols and not any('\t'in str(q)or '\n'in str(q)or'|'in str(q)for q in v),v
   f.write('\t'.join(map(str,v))+'\n')
out=[];rows=[];flips=[]
for i,k in pairs.items():
 if i==118:continue # Separate Unitora addresses at 4-10-5 and 4-10-16
 x,v,q=check_pair(i,k)
 ident=v['key']
 assert x['g']=='F' and all(z['platform']!='c' for z in x['obs'])
 assert all(any(getflags(z['addr'])[n]&getflags(v['addr'])[n] for z in [x]+x['obs'])for n in (0,1))
 raw=j(v['src']);r=next(z for z in raw['rows']if 'c'+str(z.get('poiId'))==ident)
 assert (v['name'],v['addr'],v['r'],v['v'],v['lst'],v['date'])==(r['name'],r['address'],r['commentScore'],r['commentCount'],raw['url'],raw['accessed'][:10])
 item=dict(key=ident,joint=k,kind='r',name=v['name'],native=v['name'],r=v['r'],v=v['v'],cat=['Restaurant'],addr=v['addr'],url='https://you.ctrip.com/yougourmet/restdetail/tokyo294/'+ident[1:]+'.html',listpage=v['lst'],ratingpage=v['lst'],date=v['date'],platform='c',source='Ctrip',foods=r.get('foods')or[],lat=None,lon=None)
 out.append(item)
 prev=evaluate(c,'F',x['obs']);new=evaluate(c,'F',x['obs']+[item])
 assert prev['band']==x['band']
 assert new['band']==q['band'] and new['q']==q['q']
 row=[k,x['name'],x['addr'],ident,item['name'],item['addr'],item['r'],item['v'],prev['band']or'Below',new['band']or'Below',round(new['q'],6),item['date'],v['src'],item['listpage']]
 rows.append(row)
 if bool(prev['band'])!=bool(new['band']):flips.append(row)
assert len(out)==len({x['key']for x in out})==len({x['joint']for x in out})
assert sorted(x[0]for x in flips)==['t1662837','w433196']
(B/'ty.ct-extra.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
table('ty.ct-extra.tsv',rows,14)
table('ty.ct-changes.tsv',flips,14)
print('Matched',len(rows),'preserved in final selection',sum(z[0]in f for z in rows),'changes',[(z[0],z[3],z[10])for z in flips])
table('ty.proposals.tsv',"""w433196|F|21|Shiseido Parlour Ginza Restaurant|資生堂パーラー 銀座本店レストラン|Ginza yoshoku|The kitchen devised its meat croquette in 1931. A quick fry and a finish in the oven give the béchamel filling a crisp shell, served with tomato sauce and fried parsley.|Go to the restaurant on floors four and five. Try the meat croquettes or chicken rice, two favorites of writer Shotaro Ikenami. The café is on floor three.|https://parlour.shiseido.co.jp/shoplist/restaurantginza/|The Ctrip restaurant address gives the same two floors as the shop and the independent literary guide. The historic croquette and its preparation distinguish this Ginza dining room from a dessert stop.
t1662837|F|21|Nodaiwa Azabu Iikura|野田岩 麻布飯倉本店|Two ways with eel|The Higashiazabu eel kitchen offers shirayaki, grilled without a glaze, alongside kabayaki brushed with a sweet soy sauce.|Ask whether you can start with shirayaki before ordering the glazed eel over rice. The listing also mentions an eel omelet. Confirm the day’s menu before a special trip.|https://you.ctrip.com/yougourmet/restdetail/tokyo294/10562105.html|The Ctrip entry for the Azabu Iikura main shop matches two other platforms at 1-5-4 Higashiazabu. Its list of dishes supports a contrast of plain and glazed eel in central Tokyo.""",10)
table('ty.pins.tsv',"""w433196|35.668557|139.761894|https://parlour.shiseido.co.jp/shoplist/restaurantginza/|The restaurant lists 8-8-3 Ginza, floors four and five. Google, Ctrip and the independent guide specify those floors. Retain the restaurant pin.
t1662837|35.658123|139.743371|https://you.ctrip.com/yougourmet/restaurantlist/tokyo294.html|Google, Tripadvisor and Ctrip agree on 1-5-4 Higashiazabu for the Azabu Iikura main shop. Retain the existing restaurant pin.""",5)
table('ty.discovery.tsv',"""F|Shiseido Parlour Ginza Restaurant|https://you.ctrip.com/yougourmet/restaurantlist/tokyo294/p5.html|2026-12-26|The Ctrip address explicitly gives 8-8-3 Ginza, floors four and five, and a rating of 4.5 from 114. Its featured foods lean toward desserts. The rating is assigned to the listed restaurant only. Café reviews may overlap.|w433196
F|Shiseido Parlour Ginza Restaurant|https://co-trip.jp/article/630573?page=2|2026-12-27|The literary walk identifies the fourth and fifth floors and names meat croquettes and chicken rice as favorites of writer Shotaro Ikenami. The reporter links the brand’s beginnings to the soda fountain in a pharmacy.|w433196
F|Shiseido Parlour Ginza Restaurant|https://parlour.shiseido.co.jp/shoplist/restaurantginza/|2026-12-28|The operator distinguishes the fourth and fifth floor restaurant from the third floor café and first floor shop. The restaurant usually closes Mondays except public holidays. It lists shorter hours with last orders at 8 pm on December 28 and 29, 2026.|w433196
F|Shiseido Parlour Ginza Restaurant|https://parlour.shiseido.co.jp/restaurants/traditionalmenu/index.html?menu_id=03|2026-12-28|The company dates its meat croquette to 1931. Béchamel binds the center and the kitchen fries the breaded croquette briefly before finishing it in an oven. Tomato sauce and fried parsley accompany it.|w433196
F|Nodaiwa Azabu Iikura|https://you.ctrip.com/yougourmet/restaurantlist/tokyo294.html|2026-12-26|The listing identifies the main shop at 1-5-4 Higashiazabu and gives 4.8 from 173 reviews. It names unglazed eel, glazed eel over rice and eel omelet. Current availability and set combinations remain unconfirmed.|t1662837""",6)
