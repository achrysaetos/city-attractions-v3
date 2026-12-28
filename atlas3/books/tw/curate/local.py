def twtitle(n):
 return cc(n,'//h1')[0] or idx()[str(n)][6]
def zh(n,types,names,**kw):
 G(n,types,names,lang='zh-Hant',title=kw.pop('title',None) or twtitle(n),**kw)
def taipei(add):
 return re.match('^(?:台|臺)北市',add) is not None
def bobby(n):
 for t in cc(n,'//article/div[.//p]'):
  if ' 地址 'not in t:continue
  h,a=t.split(' 地址 ',1)
  h=h.split(' 門票')[0].removesuffix('一日遊')
  a=re.split(r'\s*(?:，\s*地圖|\( 地圖|（入口| 捷運 | 交通 | 開放 | 營業時間| 開放時間| 🚇)',a)[0].strip()
  if not taipei(a) and h!='電影街':continue
  assert len(h)<35 and len(a)<65,(n,h,a)
  yield h,a
bwyear='Headline says 2027. Published in 2026.'
omit('1 5 6 8 10 13 14 32 40 42 43 45 47 48-50 66 98','Landing pages, indexes and feeds.')
zh(11,'F',list(bobby(11)),note=bwyear)
def bobby_food():
 for s in cc(12,'//article//p'):
  if '地址' not in s:continue
  h=re.sub(r'^詳\s*細文章\s*：\s*','',s.split('｜')[0]).strip()
  a=re.split(r'\s*(?:\(|（|， | 營業| Google| [gG]oogle)',s.split('地址')[-1].strip().lstrip('：').strip())[0]
  a=re.sub('^103(?=台北市)','',a)
  if not taipei(a):continue
  assert len(h)<34 and len(a)<45,(h,a)
  yield h,a
zh(12,'F',list(bobby_food()),take='Addressed Taipei City restaurants from the station chapters',note='Older station guide. The Tamsui stops are outside the city. Check branch status.')
zh(129,'SSSRRRRSEAAAFFF',[('彩虹斑馬線（6號彩虹）','西門站6號出口')]+list(bobby(129)),take='Named Ximen stops and the food chapter, excluding lodging',note=bwyear)
def bobby_city():
 t=list(bobby(140))
 items=[];kinds=''
 for place,a in t:
  if place.endswith('季') or '二子坪' in place:continue
  if place=='台灣大學＆公館商圈':items.extend([('台灣大學',a),('公館商圈','捷運公館站')]);kinds+='SA';continue
  if place=='龍山寺＆萬華夜市':items.extend([('龍山寺',a),('萬華夜市','萬華區')]);kinds+='SA';continue
  if place=='國父紀念館':place='中山公園'
  if place=='白石湖吊橋＆草莓園':place='白石湖吊橋'
  if place=='陽明山冷水坑':
   items.append((place,a));kinds+='S'
   place='陽明山夢幻湖';a='陽明山'
  kind='A' if place in ('北投','貓空','西門町商圈','華山文創園區','松山文創園區','剝皮寮歷史街區','寶藏巖聚落','陽明山平菁街櫻花巷') else 'E' if place in ('兒童新樂園','虎山親山步道') else 'S'
  items.append((place,a));kinds+=kind
 zh(140,kinds,items,take='Taipei City outings only, omitting flower calendars and the Erziping boundary case',note=bwyear+' The author specifically reports the main Sun Yat-sen Memorial Hall closed for renovation. The surrounding park remains a separate visit.')
bobby_city()
omit('18 22','Individual restaurants.')
def nash(n):
 hits=[]
 for h in article(n).xpath('//article//h3'):
  t=string(h)
  if not t or t=='延伸閱讀':continue
  place=t.split(' ',1)[-1]
  block=next((s for s in follow(h) if s.startswith('地址：')),None)
  assert block,(n,place)
  loc=re.split(' 捷運| 營業| 電話| 價格| 食記| 時間| 交通',block[3:])[0].strip()
  assert len(loc)<52,(n,loc)
  if taipei(loc):hits.append((place,loc))
 zh(n,'F',hits,take='Addressed Taipei City entries from the main list',note='Focused local roundup. The publisher updates many articles together. Treat as one writer and verify branch status.')
for _n in (19,21,25,27,33):nash(_n)
omit('20 23-24 26 28-31 34-35 37-39 130','Broader, overlapping or highly repetitive station and event compilations left aside in favour of shorter routes and specialities.')
nash(36)
GUIDES['36'].update(coverage='Beitou District addresses by Zhongyi, Fuxinggang, Beitou and Xinbeitou stations',note='The writer explicitly says the title station, Guandu, has no reviewed restaurants here. Omitted all Tamsui and other New Taipei entries. Verify market stall numbers.')
def gomaji(n,s=''):
 z=string(article(n).xpath('//article')[0])
 places=terms(s) if s else [re.split(r'[#＃]\d+[： ]*',x)[-1]for x in cc(n,'//article//h2|//article//h3')]
 loc=re.findall(r'地址[:：] *(?:\d{3,6})?([台臺新].{1,47}?)(?:\s+(?:電話|營業|官網|粉絲|☎)|\(|（)',z)
 assert len(places)==len(loc),(n,places,loc)
 zh(n,'F',[(h,a)for h,a in zip(places,loc)if taipei(a)],take='Addressed Taipei City entries only',note='Commercial editorial guide. Excludes linked coupon offers. Recheck business status.')
gomaji(41,'摸摸桃子洋菓子 Gâteau de momochee|Poffertjes cafe 荷蘭小鬆餅|Miss V Bakery|卜卜商店|點冰室·ジャビン|漫拾|東橋商店')
gomaji(44)
gomaji(46)
gomaji(131,'陸角 Omurice|壽司爸|柑橘 Shinn|富士咖哩 Fuji Curry|ABG Coffee|passer|舒適圈 · Comfort Zone|蔣記家薌麵')
omit('141 149','Earlier guides to businesses in both Taipei and New Taipei. More recent dining alternatives available.')

