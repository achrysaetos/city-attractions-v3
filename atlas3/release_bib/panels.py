"""Find close name and rating fragments in the local article collection. For internal review."""
import re,gzip,csv,json,unicodedata as ud
from pathlib import Path
from lxml import html
ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'release_bib'
def load(p):
 with (ROOT/p).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def norm(s):return ''.join(ch for ch in ud.normalize('NFKD',s.casefold())if ch.isalnum())
def forms(s):
 a=[s.split('(')[0].strip(),s]
 for i in a[:]:
  a.extend([z.strip() for z in re.findall('[一-龥]{3,}|[a-zA-Z0-9 -]{6,}',i)])
 return {norm(i)for i in a if len(norm(i))>=3}
orig={z['Test ID']:z for z in load('builds/proofs/Checks/Guide-comparison.csv')if re.fullmatch('..M[0-9]+',z['Test ID']) and z['Match']!='direct'}
M={r['Mention ID']:r for r in load('release_guides/data/Mentions.csv')}
terms={k:forms(r['Entry']) for k,r in orig.items()}
for l in open(HERE/'context.tsv'):
 k,*ids=l.split()
 for mid in ids:
  for w in forms(M[k[:2]+'-G'+mid]['Source name']):terms[k].add(w)
extras={'twM05':'大橋頭米糕','twM09':'小酌之家','twM10':'雄記蔥抓餅','twM13':'人和園','twM26':'松竹園','twM31':'醉楓園','twM36':'有有1969','hkM45':'石記廚房','hkM60':'靠得住','hkM17':'好湯好麵','hkM31':'劉森記','hkM44':'蛇王良','hkM65':'詠藜園'}
for k,s in extras.items():terms[k].add(s)
for c in ('tw','sg','hk'):
 official=0;printed=set()
 for p in sorted((ROOT/'books'/c/'downloads').glob('*.html.gz')):
  b=gzip.open(p).read().decode('utf-8','ignore')
  if 'aggregaterating' in b.lower():official+=1
  try:root=html.fromstring(b)
  except:continue
  s=' '.join((' '.join(root.xpath('//body//text()'))).split())
  title=root.xpath('string(//title)')[:44]
  # Scan any decimal rating and any specific rating/count label.
  for m in re.finditer(r'(?i)\b[2345][.．]\d\b|[2345][.．]\d[分顆星/]|\d[0-9,.]+\s*[+多萬千]?\s*(?:ratings?|reviews?|則|個評|人評|評分|評論)|Google\s*(?:review|rating|評)|OpenRice',s):
   text=s[max(0,m.start()-530):m.end()+530]
   n=norm(text)
   for k,f in terms.items():
    if k[:2]!=c:continue
    found=next((w for w in sorted(f,key=len,reverse=True) if w in n),None)
    tag=(k,p.name,m[0])
    if found and tag not in printed:
     printed.add(tag)
     print(k,found,p.stem,title,m[0],s[max(0,m.start()-27):m.end()+27],flush=True)
 print(c,official,'json ld')
