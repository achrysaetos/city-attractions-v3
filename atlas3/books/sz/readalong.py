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

def eytext(n):return string(article(n).xpath('//main')[0]).split('From: ')[-1]
def eylook(seq='',limit=780):
 for i in idlist(seq,'EY'):
  t=eytext(i)
  print(i,'/'.join(re.findall(r'[\u4e00-\u9fff]{2,}',t))[:260])
  print(proper(t)[:limit])
def eybold(seq=''):
 for i in idlist(seq,'EY'):
  q=article(i).xpath('//main')[0]
  print(i,'|'.join(string(e)for e in q.xpath('.//strong|.//b') if string(e) and not string(e).endswith((':','：'))))
def eyden(seq,pattern,after=38,before=13):
 for i in idlist(seq,'EY'):
  print(i,' | '.join(re.findall('.{0,'+str(before)+'}(?:'+pattern+').{0,'+str(after)+'}',eytext(i))))

def load_ur():
 import ast
 for name in ('sources','t_more'):
  src=(home/'curate'/(name+'.py')).read_text()
  body=ast.parse(src)
  m=ast.Module(body=[f for f in body.body if isinstance(f,ast.FunctionDef)and f.name in {'utr','uh','ubranches','ux','u_numbered','ua','hn_titles','hn_addr','hn_body'}],type_ignores=[])
  exec(compile(m,'article-read','exec'),globals())
load_ur()
def uhead(seq,count=31,limit=23,pat='',exclude=''):
 for n in idlist(seq,'UR'):
  v=[(i,t)for i,t in enumerate(uh(n),1)if re.search(pat,t)and not(exclude and re.search(exclude,t))]
  print(n,'|'.join(str(i)+' '+t[:limit]for i,t in v[:count]))
def upair(seq,x='ux',nm=''):
 for n in idlist(seq,'UR'):
  h=u_numbered(n,'')if not nm else nm(n)
  ad=ux(n)if x=='ux'else ua(n)
  print(n,'\n', ' | '.join('%s %s %s'%(j+1,h[j] if j<len(h)else'---',ad[j]if j<len(ad)else'---')for j in range(max(len(ad),len(h)))))
def ucheck(seq):
 for n in idlist(seq,'UR'):
  t=utr(n)
  print(n,''.join(re.findall('.{0,7}(?:結業|停業|搬遷|倒閉|停業|暫停|復業|已關閉|贊助|特約|專題推廣|合作夥伴|廣告|即將開|注意事項).{0,11}',t)[:4]),' | '.join(s for s in ux(n)if len(s)>32 or len(s)<8 or re.search(r'人均|開車|可按|^\S+[a-zA-Z][ ]|時間|—|連結',s))[:92])
def compact_u(seq,nm=None,extra=None,maxlen=13):
 for n in idlist(seq,'UR'):
  a=ux(n)if extra is None else extra(n)
  h=u_numbered(n,'')if nm is None else nm(n)
  print(n," | ".join(f"{j+1}.{h[j][:maxlen]if j<len(h)else'-'}:{(a[j]if len(a[j])<17 else a[j][:6]+'·'+a[j][-6:])if j<len(a)else'-'}" for j in range(max(len(h),len(a)))))
def eyheads(n):
 return [string(e)for e in article(n).xpath('//main//div[@class="articlelist-item-left-title"]')]
def eycaps(n):
 t=string(article(n).xpath('//main')[0]);return [s[s.index(a):]for s,a in zip(t.split('Read more >'),eyheads(n)) if a in s]
def caplook(seq,pattern='',cap=128):
 for n in idlist(seq,'EY'):print(n,' '.join(s[:cap]for s in eycaps(n)if re.search(pattern,s,re.I)))
def gs_text(n):
 return re.split('延伸[閲閱]讀[：:]? (?=[^，。]{7,54}（? ?(?:深圳|春|秋|冬|踏|灣|盤|訪|工業|中國|大灣|音樂|一|東京|北上))|猜你喜歡',maintext(n))[0]
def ggspots(seq,pat='地址[：:]|地點[：:]|位置[：:]|交通[：:]|[開關]閉|休業|已拆|遷址|停業|開業|預約|暫停|限制|禁止',before=6,after=27,limit=397):
 for n in idlist(seq,'GG'):
  t=maintext(n)
  print(n,' | '.join(t[max(0,m.start()-before):m.end()+after]for m in re.finditer(pat,t,re.I))[:limit])
def gsclip(seq,rx,limit=350):
 for n in idlist(seq,'GG'):
  t=maintext(n).rsplit('延伸閲讀：',1)[0]
  print(n,' '.join(dict.fromkeys(q[:39]for q in re.split('[，。、！（）「」 ]',t)if re.search(rx,q)))[:limit])
def hpack(seq,a=True,h=True,w=19,lim=160,first=0):
 for n in idlist(seq,'HN'):
  auth=article(n).xpath('//meta[@name="author"]/@content')[0]
  t=hn_body(n)
  print(n,auth, len(hn_addr(n)),len(hn_titles(n)),' / '.join(re.findall('.{0,6}(?:結業|停業|搬遷|倒閉|停業|暫停|復業|已關閉|贊助|專題推廣|合作夥伴|廣告|即將開|已禁止|禁止[入登]|注意事項).{0,11}',t)[:3]))
  if h:print(' '.join(s[:w]for s in hn_titles(n))[:lim])
  if a:print('/'.join(q[:27]for q in hn_addr(n))[:lim])
  if first:print(t[:first])
def hspot(seq,pat,b=5,a=14,lim=140):
 for n in idlist(seq,'HN'):
  t=hn_body(n)
  print(n,' '.join(t[max(0,m.start()-b):m.end()+a]for m in re.finditer(pat,t))[:lim])
def slocal():
 import ast
 m=ast.parse(Path('curate/u_five.py').read_text())
 exec(compile(ast.Module(body=[f for f in m.body if isinstance(f,ast.FunctionDef)and f.name in {'sz_article'}],type_ignores=[]),'<press>','exec'),globals())
slocal()
szkey='湿地|市场|香港|体验馆|公园|剧场|景区|村|博物|古迹|路线|线路|度假|馆|楼|镇|遗址|街|廊|接待|地址|入场|预约|基地|时间|门票|场馆|图书|打卡|商城|剧院|购物|古城|公路|书店|景点|寺|美食|商店|餐厅|茶楼|咖啡|老字号|园区|地铁|夜市|店铺|店|食堂|步行|蓝道|绿道|海岸|商圈|品牌|广场|步道'
def spre(seq,pub='GCN SZP ST',rx=szkey,lim=125,head=7):
 for n in idlist(seq,pub):
  b=sz_article(n)
  chunks=[q for q in re.split('[。：“”！？；， ]',b)if re.search(rx,q)]
  print(n,len(b),idx()[n][6][:head]if head else '',' '.join(dict.fromkeys(chunks))[:lim])
