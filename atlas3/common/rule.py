import math,json,sys,csv,re,unicodedata
from collections import defaultdict,Counter
from pathlib import Path
from functools import lru_cache
root=Path(__file__).resolve().parent.parent
def read(f):return json.loads(Path(f).read_text())
def write(f,obj):
 p=Path(f);tmp=p.with_suffix('.next');tmp.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')));tmp.replace(p)
P=read(root/'common/policy.json')
names=dict(zip('sh ty ky os sz bj tw hk sg'.split(),('Shanghai','Tokyo','Kyoto','Osaka','Shenzhen','Beijing','Taipei','Hong Kong','Singapore')))
teams={c:'china'if c in ['sh','sz','bj']else 'japan'if c in ['ty','ky','os']else 'islands'for c in names}
CATS=P['category'];CODES='ASFRE'
cn=['sh','bj','sz']
def teamfile(c,suf):return root/teams[c]/f'{c}.{suf}'
def tsv(p):
 return [[f.strip() for f in l.rstrip('\r\n').split('\t')]for l in Path(p).read_text(encoding='utf-8-sig').splitlines() if l.strip()and not l.startswith('#')]if Path(p).exists()else[]
def clean(s):return re.sub(r'\s+',' ',str(s or '')).strip()
def fold(s):return ''.join(q for q in unicodedata.normalize('NFKD',str(s or '')).lower()if not unicodedata.combining(q))
def norm(s):return ''.join(ch for ch in fold(s) if ch.isalnum())
def cap(x):return max(0,min(1,x))
def primary(obs):return sorted(obs,key=lambda o:(-o['v'],o['key']))[0]
def evidence(pairs):
 top=primary(pairs)
 n=top['v'];r=top['r']
 q=sum(o['r']*math.sqrt(o['v'])for o in pairs)/sum(math.sqrt(o['v']) for o in pairs)
 veto=[o['key']for o in pairs if o['v']>=100 and(o['r']<3.5 or (o['r']<3.9 and o['v']*4>=n))]
 return n,r,q,veto
def evaluate(c,g,pairs,b=None):
 if g not in CODES or not pairs:return {'band':'','routes':[],'index':0,'n':0,'r':0,'q':0,'reason':'Outside destination scope','margin':None,'agreement':0,'issues':[],'veto':[]}
 n,r,q,veto=evidence(pairs)
 b=b or P['scales'][c]
 m=sum(o['r']>=P['agreement'][g] and o['v']>=100 for o in pairs)
 grades={};passroutes=[];tol=1e-9
 for name,(minimum,scale,leading,rating)in P['bands'][g].items():
  n0=max(minimum,math.ceil(b*scale-tol))
  failed=[]
  if n<n0:failed.append(f'count below {n0:,}')
  if r+tol<leading:failed.append(f'leading stars below {leading:.1f}')
  if q+tol<rating:failed.append(f'combined stars below {rating:.2f}')
  if name=='Agreement' and m<2:failed.append(f'need two listings at {P["agreement"][g]:.1f} with 100+')
  if not failed:passroutes.append(name)
  grades[name]=failed
 floor=P['floor'][g];adj=(n*q+320)/(n+80)
 index=45*cap((adj-floor)/(4.90-floor))+45*cap(math.log2(1+n/b)/6)+10*min(1,m/2)
 reason=''
 if veto:reason='Substantial low rating on '+', '.join(veto)
 elif not passroutes:
  closest=min(grades,key=lambda k:len(grades[k]))
  reason='Missed all paths. '+closest+' path needs more evidence ('+', '.join(grades[closest])+').'
 return dict(band=passroutes[0]if passroutes and not veto else'',routes=passroutes,index=round(index,8),n=n,r=r,q=q,reason=reason,agreement=m,issues=grades,veto=veto,adjusted=adj)
def sortkey(x):
 return (x['grade']!='22',-x['index'],-x['v'],-x['q'],x['key'])
def rx(pattern):return re.compile(pattern,re.I)
def types(rows):
 tag=' | '.join(dict.fromkeys(fold(t) for a in rows for t in (a.get('cat')or[]) if t))
 name=fold(primary(rows)['name'])
 terms=' | '.join(dict.fromkeys(fold(t) for a in rows for t in [a['name'],a.get('native')] if t))
 f=any(o.get('kind')=='r'for o in rows)
 if re.search(r'\bhawker (?:centre|center)|food centre|food cent(?:er|re)\b|food village|food hall|美食中[心]|小贩中心',name)and not 'market'in name:return 'F'
 if re.search(r'\b(?:night|street|fabric|wet|flea|traditional|electronics|floating|wholesale|farmers.?|fish|antique|flower|bird|day|sunday|morning|jade|pear[ls]+|seafood) market$|shopping street|购物街|古街|夜市$|商店街|市场$|市場$|古镇$|老街$|水乡$|步行街$|美食街$|胡同$|艺术区$|漁村$|老城$|water town|old (street|town)|street market|pedestrian street|neighborhood|shopping district|\bmarket & food (?:centre|center)',name) and not f:return 'A'
 if not f and re.search(r'\bneighborhoods?\b|historic walking area|夜市|古镇古村|^market$|[a-z ]market[s]?(?:$| \|)|^market \|',tag) and not re.search(r'museum|her[i]?tage building|hospital|supermarket|flea market store|gallery|hotel|restaurant|cafe|school',tag):return 'A'
 if re.search(r'cooking class|tea ceremony|kimono rental|cabaret show|food tour|sake tasting|whisky tasting|escape room',name):return 'E'
 if re.search(r'^hotel\b|\b(?:lodging|resort hotel|hostel|hotel)\b',tag)and not f and not re.search(r'bar|restaurant|coffee|theme park|shopping mall|theate|sight|lounge|shop|museum|spa |historic|landmark|blossom',tag):return 'X'
 if f:return 'F'
 if re.search(r'(^|\| )((bus|subway|ferry|metro|train|light rail|taxi) (stop|station|stand)|parking lot|airport terminal|clinic|hospital|dental clinic|hair salon|atm)( \||$)',tag) and not re.search(r'historic|travel|landmark|heritage|tourist|shopping|sight',tag):return 'X'
 if re.search(r'museum|\bart gallery\b|art museums|博物馆|美術館|temple|shrine|shinto|寺院|aquarium|植物园|botanical|花園|garden|cathedral|mosque|park tower|memorial hall|城墙|纪念馆|教堂|shogun|monastery|palace|historic site|castle',name)and not re.search(r'restaurant|bar |store|cafe|hotel|coffee|night market|food centre|theatre|entertainment|observation deck ticket',tag):return 'S'
 if re.search(r'workshop|cooking (school|class)|spa\b|theat[er]{2}|theatri|performance|amusement|theme park|hot spring bath|public bath|onsen|bathhouse|cinema|boat tour|ferry service|classes|adventure|ski resort|aquatic centre|music venue|clubs? & discos|dance club|sports complex|stadium|cruises?|cooking class|opera house|comedy club|kar[a]?oke|massage|karting|水上乐园|主题乐园|游乐园|温泉|演出|剧院|游船|体验|游轮|escap[e]|zipline|游戏|martial arts school|climbing gym|bowling alley|surf school|tour operator|game center|video arcade|immersive art',tag) or re.search(r'teamlab|disneyland|disneysea|cruises?\b|theatre$|circus|cooking class|night safari|roller coaster|theme park|onsen$|universal studios|ropeway|cable car',name):return 'E'
 if re.search(r'\b(?:restaurant|cafe|cafeteria|bistro|bar|bakery|brunch|tavern|pub|coffee shop|coffee roastery|noodle shop|sweets shop|cake shop|frozen dessert|ice cream shop|pastry shop|coffee store|confectionery|teahouse|tea house|tea room|croissant|noodle house|delivery service|wine bar|brewpub|steak house|hawker stall|dessert shop|juice shop|food court|bubble tea store|doughnut|coffee stand|food stand|beer hall|pizza|takeaway|breakfast|cafeterias|sandwich shop|beer garden|tea salon)\b',tag) and not re.search(r'shopping mall|department store|museum|temple|art gallery|landmark|book store',tag):return 'F'
 if re.search(r'shopping (street|district|arcade)|lanes?$|market$|promenade|walking street|\b(?:street|island|village|quay|town|neighbourhood|neighborhood|district|boulevard|alley|avenue|riverside|lanes|nightlife district|waterfront|backstreets|yokocho|sando|baza+rs?)$|商圈|片区|里弄|古城|美食城$|老城区|创意园|大街|渔村|旧街|[巷路街町里坊鎮鎭鎮坂区區村]$',name)and not re.search('station|hotel|store|restaurant|department|theater|cafe|temple|museum|club|sculpture',tag):return 'A'
 if re.search(r'food market|farmer|夜市|古镇古村|町並み|historic walking|neighborhoods|night market|wet market|wholesale market|flea & street market|piers & boardwalks',tag):return 'A'
 if re.search(r'museum|garden|historical landmark|palace|stadium|concert hall|shrine|buddhist temple|cathedral|castle|place of worship|church|sculpture|public library|art gallery|city park|nature reserve|beach|waterfall|galleries|sacred & religious|botanical|lookout',tag):return 'S'
 if re.search(r'\b(?:shopping|store|shops?|mall|boutique|electronics|department|jeweler|gift and souvenir|bookstore|shopping mall|clothing|souvenir|factory outlet|supermarket|wholesaler)\b|购物|商场|免税|百货|書店|书店',tag)or any(a.get('kind')=='p'for a in rows):return 'R'
 if '城市漫步'in tag or re.search('commercial street|art district|street market|district|shopping street|town|village|地区|步行街|[街巷坊坂町]|艺术区|古镇|创意园',terms):return 'A'
 if re.search('restaurant|izakaya|starbucks|cafe|coffee|yakiniku|ramen|sushi|yakitori|gyoza|pizzeria|bakery|donuts|noodles|food centre|dessert|拉面|寿司|冰淇淋|火锅|餐厅|料理|小吃|鱼锅|麺館',name):return 'F'
 return 'S'
