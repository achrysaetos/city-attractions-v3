from pathlib import Path
from lxml import etree as ET
import fitz,re,unicodedata,json,sys,collections
from zipfile import ZipFile
f=Path(sys.argv[1] if len(sys.argv)>1 else 'test.xlsx')
d=fitz.open('pdfproof/'+f.stem+'.pdf')
H='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
z=ZipFile(f)
def tx(x):return ''.join(t.text or '' for t in x.iter(H+'t'))
r=[tx(x)for x in ET.fromstring(z.read('xl/sharedStrings.xml'))]
def comp(s):
 return ''.join(x for x in unicodedata.normalize('NFKC',s).casefold()if x.isalnum())
pools=collections.defaultdict(lambda:collections.defaultdict(str))
for p in d:
 t=p.get_text()
 assert not re.search('#(###|REF|NAME|VALUE|DIV|N/A|NUM|NULL)|Err:|�',t),(p.number,t[:80])
 title=t.split('/')[0].strip()
 if 'Places worth the trip' in t:
  layout={'C':(62,222),'D':(222,303),'F':(364,454),'G':(455,574),'J':(675,917),'K':(917,1180)}
  headx=next(a[0]for a in p.get_text('words')if a[4]=='Why' and a[1]<72)
  factor=(headx-18.72)/(782.36-18.72)
  layout={k:tuple(18.72+(x-18.72)*factor for x in v)for k,v in layout.items()}
 elif title=='Suggested outings':layout={'B':(17,117),'C':(117,317),'D':(317,678),'E':(678,1169)};title='Outings'
 elif title=='Area notes':layout={'B':(17,107),'C':(107,262),'D':(262,422),'E':(422,602),'F':(602,940),'H':(1001,1169)};title='Areas'
 else:continue
 words=p.get_text('words')
 for col,(l,h) in layout.items():
  s=''.join(a[4] for a in words if l<=a[0]<h)
  pools[title][col]+=comp(s)
def lookup(c):
 if c.get('t')=='str':return c.findtext(H+'v')
 if c.get('t')=='s':return r[int(c.find(H+'v').text)]
 if c.get('t')=='inlineStr':return tx(c)
 return ''
checks=0;err=[]
for title,info in json.load(open('details.json')).items():
 if not info.get('checks') and title not in ('Areas','Outings'):continue
 assert title in pools,title
 tree=ET.fromstring(z.read('xl/worksheets/sheet%d.xml'%info['num']))
 for cell in tree.iter(H+'c'):
  col,num=re.fullmatch('([A-Z]+)([0-9]+)',cell.get('r')).groups()
  if int(num)<6 or col not in pools[title]:continue
  val=lookup(cell)
  if not val:continue
  checks+=1
  cv=comp(val);pool=pools[title][col]
  if cv in pool:continue
  i=pool.find(cv[:16]);j=pool.find(cv[-16:])
  err.append((title,col,num,cv[:38],pool[i:i+38]if i!=-1 else 'front missing',cv[-38:],pool[j-22:j+16]if j!=-1 else 'end missing'))
print(len(d),'pages',len(pools),'body sheets',checks,'text cells',len(err),'mismatches',collections.Counter(x[1]for x in err))
for row in err[:10]:print(*row)
json.dump(err,open('print-review.json','w'),ensure_ascii=False)
if err or checks<10000:sys.exit(1)
