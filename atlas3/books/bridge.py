"""Candidate generation only. Fuzzy names, links through an address and transliterations are research leads."""
from combine import *
from rapidfuzz import process, fuzz
from opencc import OpenCC
from pypinyin import lazy_pinyin
import time,math
OC=OpenCC('t2s')
JP=('ty','ky','os')
ZH=('sz','bj','sh','tw','hk')
cn=re.compile(r'[\u3400-\u9fff]')
ja=re.compile(r'[\u3040-\u30ff\u3400-\u9fff]')
@lru_cache(None)
def simplify(v):return OC.convert(nfc(v))
@lru_cache(None)
def phonetic(v):return norm(''.join(lazy_pinyin(simplify(v))))
@lru_cache(None)
def kks():
 import pykakasi
 return pykakasi.kakasi()
@lru_cache(None)
def romaji(v):return norm(''.join(s['hepburn']for s in kks().convert(nfc(v))))
NO={'temple','shrine','japan','china','chinese','singapore','singaporecity','tokyo','kyoto','osaka','hongkong','hk','beijing','shenzhen','taipei','taiwan','shanghai','singaporeland','show','craft','mainbuilding','mainbranch','mainstore','central','sg','park','museum','garden','theatre','theater','bar','gallery','art','ramen','food','dining','restaurants','restaurant','inn','shop','shops','house','market','wetmarket','nightmarket','bookstore','antique','shopping','mall','garden','street','avenue','road','station','flagship','flagshipstore','museum','artmuseum','hotel','palace','cafe','bakery','kitchen','foodcourt','hawkercentre','hawkercenter','foodcenter','foodcentre','outlet','branch','shop','center','centre','and','beer','coffee','noodles','dumplings','bakery','foodhall','centre','oldtown','walk','main','japanese','local','island','district','banquet','store','plaza','tower','bridge','mainhall','mainbuilding','the','company','building','tour','tours','view','observatory','workshop','east','south','west','north','viewpoint','ramen','tea','sushi','japanesecuisine','sit','dinner','lunch','bazaar','local','experience','trainstation','centralstation','chickenrice','bazaar','vegan','vegetarian','daytrip','日本','東京','大阪','京都','台北','臺北','新加坡','北京','深圳','香港','中国','廣場','广场','公园','公園','总店','本店','本馆','旗舰店','中心','路口','美食','博物馆','市场','飯店','餐厅','商店','咖啡','总本店','艺术馆','夜市','駅前店','本馆','別館','东京'}
REMAP=[(r'\bcentre(s?)\b',r'center\1'),(r'\btheatres?\b','theater'),(r'\bthe\b',''),(r'\b(rds?|lu)\b','road'),(r'\bave\b','avenue'),(r'\b(st|jie)\b','street'),(r'\bmt\b','mount'),(r'\bno\.?\s*(?=\d)',''),(r'[＆&]',' and '),(r'\b(isle|is)\b','island'),(r'\bstation\b','station')]
ENG=r'(?:national|old|former|site of|traditional|historic|place|culture|cultural|heritage|main|local|vegetarian|the|music|book|food|cafe|art|modern|classic|outdoor|heritage|street|road|temple|shrine|castle|palace|(art |science )?museum|gallery|gardens?|park|avenue|house|chinese|japanese|restaurant|stall|bakery|bar|brewery|noodles?|grill|cuisine|seafood|bistro|coffee|dining|club|mall|shopping|centre|craft|shop|boutique|shopping center|district|shopping street|center|night market|market|tours?|hall|station|ice cream|tea|flagship|store|beer|bakery|exhibition|village|complex|experience|theater|theatre|beach|gardens?|island|town|hotel|waterfront|promenade|bridge|landmark|viewpoint|show|cruise|observatory|studio|main branch|library|temples|place|shopping mall|ramen|sushi|flagship store|bookstore|dim sum|building|department store)'
TERMS='美术馆 艺术馆 历史博物馆 博物馆 纪念馆 寺庙 商店街 神社 地下街 步行街 咖啡馆 风景区 公园 公園 花园 花園 景区 大酒店 百货店 总本店 老店 大饭店 市场 夜市 购物中心 百货 购物广场 商场 中心 大厦 展览馆 老街 古镇 商业街 酒店 酒家 酒楼 餐厅 总店 总本店 本店 旗舰店 旗舰店 餐馆 饭店 中华料理 料理 茶馆 咖啡 酒吧 书店 书局 本铺 商店 书屋 本馆 本社 駅 寺 路 街 园 園 宫 町 馆 楼 面 点 店'.split()
CITY={'sg':['singapore','singapore city','新加坡'],'ty':['tokyo','東京','東京都'],'ky':['kyoto','京都','京都市'],'os':['osaka','大阪','大阪市'],'bj':['beijing','peking','北京','北京市'],'sz':['shenzhen','深圳','深圳市'],'tw':['taipei','taiwan','台北','台北市','臺北','臺北市'],'hk':['hong kong','hongkong','香港'],'sh':['上海','上海市','shanghai']}
def cleanjp(s):return re.sub('ou|oo','o',s).replace('uu','u').replace('ji','zi').replace('dzu','zu')
@lru_cache(None)
def parseform(c,source):
 orig=nfc(source)
 if not orig:return {}
 best={}
 def put(t,w):
  if not t or len(t)<2 or t in NO or t.isdigit() and len(t)<4:return
  if t in best and best[t]>=w:return
  best[t]=w
 def add(v,w):
  if len(v)<2:return
  s=norm(v);put(s,w)
  if ja.search(v):
   # Script conversion and phonetic readings are proposal aids.
   if cn.search(v):
    z=norm(simplify(v));put(z,w-1 if c not in JP else w-6)
    if c not in JP:put(phonetic(z),w-12)
   if c in JP:
    r=romaji(v);put(r,w-11);put(cleanjp(r),w-14)
    for src,dst in [('jinja','shrine'),('jingu','shrine'),('koen','park'),('kouen','park'),('ji','temple'),('dera','temple'),('dori','street'),('doori','street'),('jo','castle'),('jo',''),('honkan',''),('honten','mainstore')]:
     if r.endswith(src):put(r[:-len(src)]+dst,w-15)
  elif c in JP:put(cleanjp(s),w-6)
 def patterns(s):
  for a,b in REMAP:s=re.sub(a,b,s)
  if c=='sg':
   s=re.sub(r'kamp[oau]n?g\s+(?:glam|gelam)','kampong gelam',s)
   s=re.sub(r'hawker center|market (?:and )?food center|food centre|hawker centre','food center',s)
  return s.strip(' ,')
 add(orig,100)
 simple=patterns(orig)
 add(simple,98)
 if '&' in orig:add(orig.replace('&',' '),96)
 bits=[orig,simple]
 for s in [orig,simple]:
  bits+=re.split(r'[()（）,，•·\[\]【】:「」/｜|、@]| [–—–\-] | (?:at|on|in) ',s)
  if ja.search(s):bits+=re.findall(r'[a-z][a-z0-9\'&.\- ]{2,}|[0-9\u3040-\u30ff\u3400-\u9fff]{2,}',s)
  if re.search(r'[\(\[]',s):bits.append(re.sub(r'\([^)]*\)|\[[^\]]*\]','',s))
 for x in sorted(set(s.strip(' &.-,')for s in bits if s.strip())):
  if len(x)<2:continue
  full=x in (simple,orig)
  w=97 if full else 88
  add(x,w)
  trimmed=x
  for name in CITY[c]:
   name=nfc(name)
   if trimmed.startswith(name):trimmed=trimmed[len(name):].strip()
   if trimmed.endswith(name):trimmed=trimmed[:-len(name)].strip()
  if trimmed!=x:add(trimmed,w-6)
  for a in {trimmed,x}:
   v=re.sub(r'^'+ENG+r'\b\s*|\s*\b'+ENG+r'$', '',a).strip()
   if v!=a and len(norm(v))>3:add(v,w-12)
   if ja.search(a):
    for suff in TERMS:
     if a.endswith(suff) and len(a)>=len(suff)+2:
      b=a[:-len(suff)];add(b,w-13)
      if c not in JP and suff in ('路','街','公园','寺','花园','博物馆','夜市','市场'):
       put(phonetic(b)+{'路':'road','街':'street','公园':'park','寺':'temple','花园':'garden','博物馆':'museum','夜市':'nightmarket','市场':'market'}[suff],w-15)
      break
   elif ' ' in a and len(a)>8:
    words=a.split()
    if len(words)>=3:
     put(norm(' '.join(words[:2])),w-23);put(norm(' '.join(words[-2:])),w-23)
     for wrd in words:
      if len(wrd)>=7:put(norm(wrd),w-28)
 return best
def variants(c,seq):
 out={}
 for s,k in seq:
  if not s or not isinstance(s,str):continue
  for a,w in parseform(c,s).items():out[a]=max(out.get(a,0),w-k)
 return out
def make_units(b):
 groups=defaultdict(list)
 for i,m in b.named.items():
  # Only merge address-identical, category-identical punctuation variants. Unspecified business addresses need branch review.
  tag=norm(nfc(m['searchName']))or norm(m['sourceName'])or i
  if len(tag)<4 and m['topic']in 'FRE':tag+=norm(m['sourceName'])
  groups[m['topic'],tag,norm(m['detail'])].append(i)
 def priority(g):
  supporters={b.named[m]['guide'] for m in g}& b.real
  return (-len({b.guides[v]['family']for v in supporters}),-len(supporters),-len(g),g[0])
 units={t+str(i):g for t in GROUPS for i,g in enumerate(sorted([z for (a,k,x),z in groups.items()if a==t],key=priority),1)}
 if b.units:assert units==b.units,'changed unit numbers are unsafe'
 save(b.path/'units.json',units);b.mount(units)
def index(b):
 data=defaultdict(dict);ad=defaultdict(set);mu=defaultdict(set)
 for k,x in b.pool.items():
  pick=b.picks.get(k,{})
  vs=[(q,0) for q in [x['name'],x['native'],pick.get('name'),pick.get('native'),*x.get('alt',[]),*pick.get('aliases',[])]]
  for z in x['obs']:vs.extend((z.get(a),1) for a in ('name','native'))
  for t,w in variants(b.c,vs).items():data[t][k]=w
  for a in [x.get('addr'),pick.get('addr')]+[z.get('addr')for z in x['obs']]:
   if a:ad[k].add(a)
 for k,z,*_ in b.out:
  if k not in b.pool:continue
  for t,w in variants(b.c,[(z.get('name'),6),(z.get('native'),6)]).items():data[t][k]=max(data[t].get(k,0),w)
 return data,ad
def postal(s):return set(re.findall(r'(?<!\d)(\d{6})(?!\d)',s))
def unit(s):
 return {(int(a),int(b),e.lower()) for a,b,e in re.findall(r'(?<!\d)#?(\d{1,2})[-–](\d{1,4})([a-zA-Z]?)(?!\d)',s)}
def locnorm(s):return nfc(s).replace('號','号').replace('丁目','-').replace('番地','-').replace('番','-').replace('号','').replace('－','-').replace('の','-').replace('臺','台')
@lru_cache(None)
def blocks(s):
 return {tuple(int(x)for x in a if x) for a in re.findall(r'(?<!\d)(\d{1,3})-(\d{1,4})(?:-(\d{1,4}))?(?!\d)',locnorm(s))}
@lru_cache(None)
def addrsig(c,a):
 if c=='sg':return postal(a),unit(a)
 if c in JP:return blocks(a),set()
 return set(),set()
def location(c,guide,addrs):
 if not guide or not addrs:return ''
 g,h=addrsig(c,guide)
 u=norm(locnorm(guide))
 flags=set()
 for a in sorted(addrs):
  if not a:continue
  p,q=addrsig(c,a)
  if c=='sg':
   if p and g:
    if p & g:
     flags.add('unit' if h&q else 'other unit' if h and q else 'postal')
    else:flags.add('other postal')
   elif h&q:flags.add('unit only')
  if c in JP and p&g:flags.add('block')
  v=norm(locnorm(a))
  if len(u)>=(4 if cn.search(u)else 7)and (u in v or len(v)>=7 and v in u):flags.add('address')
  if c in ZH and cn.search(guide):
   xs=re.findall('([一-鿿]{2,7}(?:路|街|道|巷|胡同))\\s*([0-9]{1,5})',locnorm(guide))
   for x,n in xs:
    if simplify(x)in simplify(locnorm(a)):
     flags.add('street'if re.search(r'\b'+n+r'(?![0-9])',a)or x+n in norm(locnorm(a))else 'check number')
 if not flags:return ''
 return next(v for v in ['unit','other unit','postal','other postal','address','street','block','check number','unit only']if v in flags)
def run(c):
 t0=time.time()
 b=Book(c);b.summary()
 make_units(b)
 print(len(b.units),'units',counts(k[0]for k in b.units),flush=True)
 data,addr=index(b)
 words=sorted(data);print('index',len(words),'in',int(time.time()-t0),flush=True)
 addrindex=defaultdict(set)
 if c=='sg':
  for k,adds in addr.items():
   for v in postal(' '.join(sorted(adds))):addrindex[v].add(k)
 byterm=defaultdict(list)
 @lru_cache(None)
 def approx(q):
  if len(q)<(3 if ja.search(q)else 5):return [(q,100,0)]if q in data else []
  return process.extract(q,words,scorer=fuzz.ratio,score_cutoff=68 if len(q)>=8 else 73 if len(q)>=5 else 79,limit=10)
 pairs={};near=defaultdict(list)
 for u,ids in b.units.items():
  row=b.named[ids[0]];ad=b.detail[u];g=u[0]
  tests=variants(b.c,[(b.named[i][a],0)for i in ids for a in ('sourceName','searchName')])
  cand={};bestexact=set();adr={}
  def score(k,s,q,w,et):
   if k not in adr:adr[k]=location(c,ad,addr[k])
   tag=adr[k];grp=b.pool[k]['g']
   s+=7 if g==grp else -3 if 'F' in (g,grp) and 'R'not in (g,grp) else -4 if grp=='X'else 0
   s+={'unit':23,'postal':10,'other unit':-17,'other postal':-15,'unit only':2,'block':7,'street':10,'address':11,'check number':-4}.get(tag,0)
   value=[round(s,2),k,et,tag,q,w]
   if k not in cand or value>cand[k]:cand[k]=value
  for term,a in tests.items():
   if len(term)>=(2 if ja.search(term)else 5)and a>=79:byterm[term].append(u)
   poss=approx(term) if a>=79 else [(term,100,0)]if term in data else []
   for term2,r,_j in poss:
    if r<100 and (a<80 or len(term)<4 and not ja.search(term)):continue
    for k,z in data[term2].items():
     et='exact'if a>=99 and z>=98 and r==100 else 'variant' if r==100 and min(a,z)>=96 else 'part'if r==100 else 'similar'
     raw=(r-100)*1.4+(.52*a+.48*z)
     if et=='part':raw-=3
     if min(a,z)<80:raw-=6
     if et=='exact':bestexact.add(k)
     score(k,raw,term,term2,et)
  if c=='sg':
   for p in sorted(postal(ad)):
    for k in sorted(addrindex.get(p,set())):
     tag=location(c,ad,addr[k])
     if tag=='unit' or len(addrindex[p])<6:score(k,54 if tag=='unit'else 40,p,p,'address')
  vs=sorted(cand.values(),key=lambda e:(-e[0],-b.pool[e[1]]['v'],e[1]))
  entries=vs[:11]+[x for x in vs[11:]if x[1]in b.picks or x[2]=='exact' or x[3]=='unit']
  pairs[u]=entries
  if bestexact:near[u]=sorted(bestexact)
  if len(pairs)%1500==0:print(len(pairs),'in',int(time.time()-t0),flush=True)
 save(b.path/'pairs.json',pairs);save(b.path/'exact.json',near)
 save(b.path/'bridges.json',{k:sorted(set(us),key=order)for k,us in sorted(byterm.items())if 1<len(us)<=40})
 save(b.path/'matcher.json',dict(generated=stamp(),lock=md(b.lock),units=md(b.path/'units.json'),pairs=md(b.path/'pairs.json'),script=md(__file__)))
 print('Scores',counts(int(vs[0][0]//10)*10 if vs else 0 for vs in pairs.values()),'time',int(time.time()-t0),flush=True)
if __name__=='__main__':
 for c in sys.argv[1:]:run(c)
