from extract import *
import itertools,sys
def loadcsv(p):
 with (home/p).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def maintext(n):
 a=article(n);p=idx()[str(n)][2]
 sel={'SM':'//*[contains(@class,"article--text")]','TI':'//*[@id="artFlag"]','CU': '//div[contains(@class,"article-main-container")]', 'JP': '//*[@id="section_main_content"]|//section[.//*[@class="itinerary__node__name"]]', 'MA': '//main//div[contains(@class,"article_content")]', 'JA': '//*[@id="anchor_1"]', 'IT': '//article/div[contains(@class,"entry-content")]', 'OO': '//article//div[contains(@class,"td-post-content ")]', 'JE': '//div[@class="entry-content"]', 'OS': '//article', 'OC': '//article','MS':'//div[@class="page-section"]','LS':'//div[@class="feature_txt"]|//div[@class="article_main"]','RA':'//article//div[contains(@class,"prose ")]','FO':'//main','FR':'//div[contains(@class,"markup")]','TWV':'//*[@id="main"]','GO':'//article'}.get(p,'//article|//main')
 parts=a.xpath(sel)
 if not parts:parts=a.xpath('//body')
 e=max(parts,key=lambda x:len(string(x)))
 if p=='WW':return string(a)
 if p=='IT':return ' '.join(string(z)for z in e.xpath('./p|./h2|./h3|./ul')).split('Osaka Vacation Checklist')[0].split('Where Are These Places Located?')[0]
 if p in ('JP','JA'):return string(e)
 if p in ('TI','GO'):return string(e)
 if p in ('SM','TWZ'):return string(a).split('Share This Article')[0].split("There's more Shanghai")[0]
 focused=' '.join(string(z)for z in e.xpath('.//p|.//li[not(.//p)]|.//h2|.//h3'))
 return string(e) if len(focused)<200 else focused
spon=re.compile(r'(?i)(?:brought to you by|presented by |partnership with|commissioned by|funded by|in cooperation with |in collaboration with|this (?:post|article|trip|feature|story|piece|guide) (?:is |was |has been |may be )?(?:sponsored|paid|hosted|supported|presented|brought|produced|provided|created)|sponsored (?:content|piece|post|by|article|review)|brand (?:partner|feature)|provided by |invite(?:d by)? (?:from|by) |thanks to our |guest of |贊助|贊助商|廣告企劃|受邀|赞助|广告策划|タイアップ|招待|PR記事|提供記事)')
closed=re.compile(r'(?i)(?:\b(?:permanently closed|is (?:now |currently )?closed|has (?:now )?closed|closed down|shut down|is (?:now )?shuttered|is no longer|ceased operation|went out of business|no longer (?:open|exists)|temporarily closed|permanently shut|under construction|moved from|has (?:now |recently )?moved)\b|闭馆改造|已关闭|已停业|閉業|閉店|已結業|遷址|已拆除)')
def checks(gs):
 snaps={};words={};mentions=defaultdict(set);risks=[]
 for row in loadcsv('work/mentions.csv'):mentions[row['guide']].add(norm(row['sourceName']))
 for n,g in gs.items():
  gi=g['guide'];t=maintext(n); snips=set()
  # Ten consecutive tokens. CJK characters are individual tokens. Remove menu items repeated by many guides before flagging.
  tokens=re.findall('[a-z0-9\u00e0-\u024f]+|[\u3040-\u9fff]',t.casefold())
  for seq in zip(*(tokens[j:]for j in range(10))):
   snips.add(hash(seq))
  snaps[gi]=snips
  words[gi]=len(tokens)
  for label,pat in [('sponsorship',spon),('change',closed)]:
   for m in pat.finditer(t):risks.append((n,label,t[max(0,m.start()-36):m.end()+55]))
  if len(tokens)<180:risks.append((n,'short',str(len(tokens))+' '+g['title'][:52]))
  if (g['published']and g['published']>'2026-12-27') or (g['modified']and g['modified']>'2026-12-27'):risks.append((n,'future',g['title'][:32]))
  if len(mentions[gi])!=g['stops']:risks.append((n,'duplicate',str(g['stops']-len(mentions[gi]))))
 freq=Counter(x for s in snaps.values()for x in s)
 for g,s in snaps.items():snaps[g]={x for x in s if freq[x]<=3}
 pairs=[]
 for a,b in itertools.combinations(snaps,2):
  u,v=snaps[a],snaps[b]
  overlap=len(u&v); ratio=overlap/max(1,min(len(u),len(v)))
  x,y=mentions[a],mentions[b]
  shared=len(x&y); sim=shared/max(1,min(len(x),len(y)))
  if (ratio>.11 and overlap>25) or (sim>=.8 and shared>=5)or (sim==1 and x==y):pairs.append([a,b,round(ratio,2),overlap,round(sim,2),shared])
 save('work/duplicate.tsv',sorted(pairs,key=lambda p:-p[2]))
 save('work/flags.tsv',sorted(risks,key=lambda p:(p[1],int(p[0]))))
 print('Pairs',len(pairs),dict(Counter(t[1]for t in risks)))
if __name__=='__main__':
 run()
 checks({n:g for n,g in GUIDES.items()if g['layer']=='Guide'})

