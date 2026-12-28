from inspect_sources import *
from functools import lru_cache
paths=dict(CU='//div[contains(@class,"article-main-container")]',JP='//*[@id="section_main_content"]|//section[.//*[@class="itinerary__node__name"]]',MA='//main//div[contains(@class,"article_content")]',JA='//*[@id="anchor_1"]',TR='//article/div[contains(@class,"entry-content")]',IT='//article/div[contains(@class,"entry-content")]',OO='//article//div[contains(@class,"td-post-content ")]',JC='//div[@class="entry-content"]',OS='//article',OC='//article')
def tag(i):return idx()[str(i)][2]
@lru_cache
def zone(i,path=''):
 a=article(i)
 for q in [path,paths.get(tag(i)),'//main//article|//article|//main','//body']:
  if q and (d:=a.xpath(q)):
   return max(d,key=lambda x:len(string(x)))
def txt(i,path=''):return string(zone(i,path))
def cap(i,path='',maxlen=430):
 s=txt(i,path)
 print(i,len(s),proper(s)[:maxlen])
def headers(seq,s='.//h2|.//h3|.//h4',lim=50,maxlen=58):
 for i in idlist(seq):
  a=zone(i)
  print(i,tag(i),len(string(a)),idx()[i][6][:29], ' / '.join(str(x+1)+' '+string(t)[:maxlen] for x,t in enumerate(a.xpath(s)[:lim]) if string(t)))
def clauses(seq,search='.',s='.//p',limit=19,width=75):
 for i in idlist(seq):
  arr=[(x+1,string(t))for x,t in enumerate(zone(i).xpath(s))if re.search(search,string(t),re.I)and len(string(t))>2]
  print(i,len(arr),' / '.join(str(x)+' '+st[:width]for x,st in arr[:limit]))
def terms_at(seq,pat,width=64,limit=8):
 for i in idlist(seq):
  t=txt(i)
  print(i,' | '.join(t[max(z.start()-width,0):z.end()+width]for z in list(re.finditer(pat,t,re.I))[:limit]))
def dates(seq):
 for i in idlist(seq):
  s=source(i);print(i,s["published"],s["modified"],s["byline"][:40],s["title"][:80]);del GUIDES[i]
def extra(seq):
 for i in idlist(seq):
  t=txt(i);print(i,' | '.join(t[max(z.start()-18,0):z.end()+35]for z in re.finditer(r"(?i)permanent(?:ly)? closed|\b(?:closed down|has closed|relocated|no longer|has moved|sponsored by|sponsored (?:article|post)|in partnership|produced with|not recommended|shut down|temporarily closed|paid for by|waste of time)\b|閉店|閉業|休業|閉館|移転|[【\[]PR[】\]]|タイアップ|取材協力|[本当]記事は.*提供|プロモーション|有料広告",t)))
def pending(seq='',p=''):
 have=({int(x['guide'][1:])for x in loadcsv("work/guides.csv")}|{int(t[0]) for t in rows("work/exclude.tsv")}) if Path("work/guides.csv").exists() else set()
 for i in idlist(seq,p):
  if int(i)not in have: print(i,tag(i),idx()[i][6][:63])
def itwords(spec):
 for i in idlist(spec):
  t=' '.join(cc(i,'//article/div[contains(@class,"entry-content")]/p'))
  t=t.split('For all the essentials')[0].split('See these places')[0]
  z=re.findall(r'(?<![.!?] )\b(?:[A-Z][\w\’\'-]+(?:\s(?:de|the|in|of|no|and|&|at|to|for))? ?)+|[ぁ-ゞ一-龥ァ-ヿ]{2,}',t)
  print(i,' | '.join(dict.fromkeys(s.strip()for s in z if len(s.strip())>2 and 'Osaka'!=s.strip()))[:1250])
def fast(seq,lim=37,w=42):
 for i in idlist(seq):
  tagname=tag(i);x=zone(i)
  h='.//h2|.//h3'
  if tagname in {"CU","JE"}:h='.//h2'
  rows1=([s for s,ad in oslist(i)]if tagname=='OS' else [string(el)for el in x.xpath(h)])
  if tagname=='CU':rows1=[s for s in rows1 if not s.startswith(('The Best Trips','The Best Luxury','15 of the','Tokyo to','How to Stay','5 Accessible'))]
  if tagname=='FO':rows1=cc(i,'//*[@class="result-item-title"]')
  bits=[]
  for j,v in enumerate(rows1[:lim],1):
   if not v or v.startswith(('Read also','Related Articles','Related Posts','Recommended','Popular Tours','Inspiration for','Report Error')):continue
   bits.append(str(j)+re.sub(r'^[\d\.]+\s*','',v)[:w])
  s=string(x)
  risk=re.findall(r"(?i)permanent(?:ly)? closed|\b(?:closed down|has closed|relocated|no longer|has moved|sponsored by|sponsored (?:article|post)|in partnership|produced with|not recommended|shut down|temporarily closed|paid for by|waste of time|closed\s*(?:\(|\d/))\b|閉店|閉業|閉館|移転|[【\[]PR[】\]]|タイアップ|取材協力|プロモーション|有料広告",s)
  g=source(i);print(i,tagname,g['published']or g['modified'],len(s),','.join(dict.fromkeys(risk)),g["title"][:32], ' / '.join(bits));del GUIDES[i]
def pwords(spec,n=560,selector='.//p'):
 for i in idlist(spec):
  t=' '.join(string(x) for x in zone(i).xpath(selector))if selector else txt(i)
  t=re.split('Spots Introduced|Author [A-Z]|Book Osaka Tours Here',t)[0]
  words=re.findall(r'(?<![.!?] )\b[A-Z][\w\’\'-]+(?:\s(?:of the|de|the|in|of|no|and|&|at|to|for))?(?:\s[A-Z][\w\’\'-]+){0,5}',t)
  print(i,' | '.join(dict.fromkeys(s for s in words if len(s)>4 and 'Osaka'!=s and not s in {'Japanese','Read also','Google Map','Official Website','Japan','Station','United States','Japan Travel','Culture Trip','English','Tour Osaka','Book Osaka Tours Here','Namba Station'}))[:n])
def ksread(seq,w=24,limit=440):
 for i in idlist(seq,'KS'):
  s=string(article(i));h=ksheads(i);v=kslabels(i)
  zz=''.join(f'{j}.{k[:w]} 'for j,k in enumerate(v,1))
  rest=[k for k in h if not re.search(r'【.*】|^[〜～]|[マ]ップ|どうして|^\\d+分|関連記事|こちらも|合わせて読みたい|以下の|お申込',k)]
  if not v:rest=h
  print(i,'◉',zz,'◌','|'.join(k[:w]for k in rest)[:680])
  risk=re.findall(r'.{0,18}(?:要予約|要予約制|事前に予|予約(?:を|が|必|制|限|推|優)|事前[予申]|移転|閉[業店鎖]|休[業止店]|公開中止|一般非公開|非公開|見学不可|拝観不可|年齢制限|整理券|撮影禁止|改修中|京都府(?!京都市)|宇治市|宇治田原|宮津市|京丹後|八幡市|長岡京市|城陽市|向日市|亀岡市|和束|左京区雲ケ畑).{0,28}',s)
  if risk:print('!', '|'.join(dict.fromkeys(risk))[:limit])
