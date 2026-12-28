from dossiers import *
from collections import defaultdict,Counter
from urllib.parse import urlsplit
import unicodedata
cats=[
 ('monja',r'monja|moheji|もんじゃ|okonomiyaki|お好み焼'),
 ('gyukatsu',r'gyu[- ]?katsu|牛かつ|牛カツ|motomura'),
 ('halal',r'halal|ハラ[ー―]?ル|gyumon|牛門|muslim'),
 ('wagyu',r'wagyu|和牛|kobe beef|神戸牛|yakiniku|焼肉|steak|鉄板焼|teppanyaki|焼き肉|genghis khan'),
 ('hotpot',r'mo[\- ]?mo[\- ]?paradise|shabu|すきやき|sukiyaki|しゃぶ|nabe|hot pot|火鍋'),
 ('sushi',r'sushi|zushi|すし|寿司|鮨|omakase'),
 ('ramen',r'ramen|拉面|らーめん|ラーメン|つけ麺|tsukemen|afuri|ichiran|tsujita|中華そば|Jangara'),
 ('noodles',r'udon|soba|そば|蕎麦|うどん|noodle'),
 ('comfort',r'tonkatsu|とんかつ|omurice|tamagoken|tempura|天ぷら|curry|カレー|eel|unagi|うなぎ|かつ丼|tendon|gyoza|餃子|gyopao'),
 ('sweets',r'cream|cafe|café|coffee|茶|tea house|matcha|kakigori|喫茶|chocolate|sweets|wagashi|taiyaki|bakery|cake|pancake|パン屋|菓子|dessert|fruit|patisser|mochi'),
 ('shisha',r'c[. ]?stand|shisha|hookah|シーシャ'),
 ('bars',r'\bbar\b|beer|pub |whisky|cocktail|izakaya|sake|居酒屋|yakitori|焼き鳥|日本酒'),
 ('nonjp',r'thai|french|burger|pizza|italian|mexican|chinese|korean|spanish|Indian|asian|western|turkish|Brazilian|Spanish|Nepalese|Sandwich|Middle Eastern')]
def group(r):
 for s in [r['name']+' '+(r.get('native') or ''),','.join(r['tags'])]:
  s=unicodedata.normalize('NFKC',s)
  for c,rgx in cats:
   if re.search(rgx,s,re.I):return c
 return 'others'
def bins(all=False):
 q=remaining('ty','F') if not all else {i:r for i,r in load('ty').items() if r['g']=='F' and r['state']=='Review'}
 sets=defaultdict(list)
 for i,r in q.items():sets[group(r)].append((i,r))
 return sets
def summary(groups='',width=18,extra=''):
 for g,rs in sorted(bins().items()):
  if g not in groups.split()and groups:
   continue
  print(g,len(rs))
  if not groups:continue
  xs=[]
  for i,r in rs:
   x=f"{i} {r['name'][:width]}"
   if 'p'in extra:x+=' '+r['area']
   if 'r'in extra:x+=' '+','.join(f"{o['platform']}{o['r']}/{o['v']}" for o in r['obs'])
   if 'a'in extra:x+=' '+r['addr'][:35]
   if 't'in extra:x+=' '+','.join(r['tags'])[:38]
   xs.append(x)
  print(('\n' if extra else '  ').join(xs))
if __name__=='__main__':
 import sys
 summary(*(sys.argv[1:2]+[int(sys.argv[2])]+sys.argv[3:] if len(sys.argv)>2 else sys.argv[1:]))
def sources():
 blocked=re.compile(r'tripadvisor|klook\.|wanderlog|tabelog|tiktok|facebook|twitter|hotpepper|x\.com|\bota\b|top-rated|trip\.com|ctrip\.com|jalan\.net|activityjapan|asoview|getyourguide|instagram|youtu|line\.me|www\.google|maps\.|res-reserve|tablecheck|epark|gurunavi|lit\.link|\/cart|login|\/private|booking\/|checkout|reservation\/|\/account|\.paypal|trip\.advisor|www\.opentable|tripadvisor|retty\.me|eplus\.jp|ticket|bookonline|\.pdf$',re.I)
 known={urlsplit(json.loads(p.read_text())['url']).netloc for p in Path('public').glob('*.meta') if re.search(r'"blocked": true|[40]0[13] Forbidden|"status": (?:401|403|429)',p.read_text())}
 hosts=Counter(); seen=set();sets=bins(True)
 plans={'tf1':'others comfort noodles ramen sweets sushi', 'tf2':'bars nonjp hotpot wagyu halal gyukatsu monja'}
 for batch,cats in plans.items():
  lst=[]
  for cat in cats.split():
   for num,r in sets[cat]:
    u=r.get('web','').split('?')[0].replace('http://','https://').split('#')[0]
    if not re.match(r'^https://[A-Za-z0-9.-]+/',u) or blocked.search(u) or u in seen:continue
    h=urlsplit(u).netloc
    if h in known or hosts[h]>=3: continue
    seen.add(u);hosts[h]+=1
    lst.append((num,u))
  Path('edit/'+batch+'.source').write_text(''.join(i+'\t'+u+'\n' for i,u in lst))
  print(batch,len(lst))
