"""Independent editorial working helpers. Public snapshots only."""
from inspect_sources import *
def selected(pub='',pattern='',after=0,limit=55,maxnum=160,parents='',excl='',url=False):
 catalog()
 known={r[3] for r in history()}
 m={idx()[n][1]for n in idlist(parents)} if parents else set()
 k=0
 for i,p,a,t,u in rows("work/links.tsv"):
  if int(i)<=after or pub and p not in pub.split() or m and a not in m or u in known:continue
  q=t+' '+unquote(urlsplit(u).path)
  if pattern and not re.search(pattern,q,re.I) or excl and re.search(excl,q,re.I):continue
  k+=1
  if k<=maxnum:print(i,p,(t or unquote(urlsplit(u).path))[:limit],unquote(urlsplit(u).path)[-53:]if url else '')
 if k>maxnum:print('more',k-maxnum)
def caught(seq='',pub='',limit=58,rest=True,urls=False):
 if rest:run()
 for i in idlist(seq,pub):
  if rest and (i in SKIP or i in GUIDES):continue
  t,k,p,u,s,_,title,n=idx()[i]
  print(i,p,title[:limit],u[-70:]if urls else '')
def hdr(seq='',x='//h2|//h3',limit=40,count=30):
 for i in idlist(seq):
  els=[(z.tag,string(z))for z in article(i).xpath(x) if string(z)]
  print(i,idx()[i][2],len(els),' | '.join(f'{j+1}.{s[:limit]}' for j,(a,s)in enumerate(els[:count])))
def focus(seq,expr='',pat='',before=40,after=75,limit=920):
 for i in idlist(seq):
  t=' '.join(string(z) for z in article(i).xpath(expr)) if expr else maintext(i)
  if pat:t=' | '.join(t[max(0,m.start()-before):m.end()+after]for m in re.finditer(pat,t,re.I))
  print(i,t[:limit])
def ft(seq,maxnum=12,cap=180,pat='Best Places|What to Do|Top Things|Recommended Attractions|Facilities|Famous Scenic|Attractions'):
 for i in idlist(seq):
  print(i,idx()[i][6][:39])
  for j,(k,t) in enumerate(sections(i)):
   if not re.search(pat,k,re.I)or j>maxnum:continue
   print(k[:35],t[:cap],proper(t[cap:])[:480])
def anchors(seq,x='//b|//strong',limit=36,count=36):
 for i in idlist(seq):
  vals=[string(z)for z in article(i).xpath(x) if string(z)]
  print(i,len(vals),'|'.join(f'{j+1}.{t[:limit]}' for j,t in enumerate(vals[:count])))
def metas(seq):
 for i in idlist(seq):
  meta(i)
  print('Dates',re.findall('.{0,15}(?:20[0-2][0-9]).{0,16}',string(article(i)))[:4])
def cuart(seq='',cap=75,count=25):
 for n in idlist(seq):
  print(n)
  for j,d in enumerate(article(n).xpath('//div[@class="item-card"]')[:count],1):
   h=d.xpath('./header/h2|./header/h3')
   if not h:continue
   name=string(h[0]);t=' '.join(string(e)for e in d.xpath('.//div[@class="item-card-content"]'))
   print(j,name[:29],proper(t)[:cap])
def byline(seq):
 for n in idlist(seq):
  d=article(n)
  print(n,','.join(str(x.get('content',''))[:24] for x in d.xpath('//meta[@name="author" or @property="article:published_time" or @property="article:modified_time"]')))
def origin(n,h=''):
 return [(url,title)for url,title in links(idx()[str(n)][1],False).items()if title and (not h or hostname(url) in h.split())]
def outbound(seq,h,pat='',skip=0,limit=24,cap=25):
 for n in idlist(seq):
  arr=origin(n,h);pair=[(i,t[:cap])for i,(u,t)in enumerate(arr,1)if i>skip and re.search(pat,t,re.I)]
  print(n,len(arr),' '.join(str(i)+' '+t for i,t in pair[:limit]),len(pair)-limit if len(pair)>limit else '')
def outsave(n,h,spec,output='work/third.tsv',pub=''):
 arr=origin(n,h)
 save(output,[[pub or idx()[str(n)][2],arr[int(i)-1][0]]for i in ids(spec)],True)
 print(n,len(ids(spec)))
def gglabels(seq='', pattern='',cap=23,maxnum=48):
 d={r[-1]:r[0]for r in rows('work/links.tsv')if r[1]=='GG'}
 seen={r[3]for r in history()};k=0
 for i in idlist(seq,'GG'):
  for a in article(i).xpath('//article[.//a[@href]]'):
   u=normalized(idx()[i][3],a.xpath('.//a/@href')[0]);s=string(a)
   if u in seen or u not in d or not re.search(pattern,s):continue
   seen.add(u);k+=1
   if k<=maxnum:print(d[u],s[:cap])
 if k>maxnum:print('more',k-maxnum)
def skipdup(f):
 def rid(u):
  p=urlsplit(u)
  if hostname(u)=='utravel.com.hk':
   q=re.search('/(?:detail/)?(\\d{4,12})(?:/|$)',p.path)
   if q:return p.netloc+q[1]
  if hostname(u)=='www.hk01.com':
   q=re.search('/(\\d{5,10})(?:/|$)',p.path)
   if q:return p.netloc+q[1]
  return unquote(u).rstrip('/')
 seen={rid(r[3])for r in history()}
 per=[]
 for r in rows(f):
  u=rid(r[-1])
  if u not in seen:per.append(r);seen.add(u)
  else:print('already',r[0],r[1][:6],u[:68])
 save(f,per)
def c_text(n):
 t=string(article(n))
 if idx()[str(n)][2]=='CI2':
  return re.split('责编|微信|本网|人民网版权所有',t.split('小字号',1)[-1])[0]
 return maintext(n).split('更多热点速报')[0]
def cspot(seq,pattern='公园|景区|村|区|馆|长城|路线|展览|门票|打卡|站|博物|参观|街|店|市场|小镇|巷|基地|中心|京城|园区|商圈|园|庙|古镇|城堡|塔|桥|皇|餐厅|体馆|公路|湿地|咖啡馆|剧场|演艺|剧院|音乐厅|步道|小院|营地|滑雪场|书房|餐馆|路线|故居|书店|广场|书院',lim=560):
 for n in idlist(seq):
  t=c_text(n)
  chunks=[q for q in re.split('[。：“”！？；， ]',t) if re.search(pattern,q)]
  print(n,len(t),' '.join(dict.fromkeys(chunks))[:lim])
import ast
def bpmn():
 import ast
 m=ast.parse(Path('curate/t_more.py').read_text())
 exec(compile(ast.Module(body=[f for f in m.body if isinstance(f,ast.FunctionDef)and f.name in {'bptext','bpmeta','tg_entry'}],type_ignores=[]),'<press>','exec'),globals())
bpmn()
bpkey='园|景区|村|馆|长城|线路|路线|展览|门票|打卡|站|参观|街|店|市场|小镇|巷|基地|中心|夜市|商圈|庙|古镇|城堡|塔|桥|皇|餐厅|饭庄|湿地|咖啡|剧场|演艺|剧院|音乐厅|步道|小院|营地|滑雪场|书房|餐馆|楼|故居|书店|广场|书院|茶馆|广场|烤鸭|^[^ ]{2,9}坊$|航线|公路|古道|小吃|寺|营地|艺术|文创|运河|商场|大集|小店|故宫|胡同|大厦|网红|非遗|登山|骑行|故乡|景点|地标|展区|购物|美食|商街|放映|展厅|老字号|地铁|城墙|遗址|集市'
def bpack(seq,pub='',rx=bpkey,lim=166,head=26):
 for n in idlist(seq,pub):
  b=bptext(n)
  y,s,au=bpmeta(n)
  chunks=[q for q in re.split('[。：“”！？；， ]',b)if re.search(rx,q)]
  print(n,len(b),y,s.split('－')[0],au if au!=s else '',idx()[n][6][:head]if head else '',' '.join(dict.fromkeys(chunks))[:lim])
def bfrag(seq,pat=bpkey,before=3,after=13,lim=140):
 for n in idlist(seq):
  b=bptext(n)
  print(n,' '.join(b[max(0,m.start()-before):m.end()+after]for m in re.finditer(pat,b))[:lim])
def te(n):
 return string(tg_entry(n)).split('Hassle-free')[0]
def ecart(n):
 return article(n).xpath('//div[@class="eccArtCon"]')[0]
def ecbody(n):
 return ' '.join(string(e)for e in ecart(n).xpath('./p[not(@class)]'))
