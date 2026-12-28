from rv import *
from cache import records,get
pr={'ky':26,'ty':13,'os':27}[z]
raw={o['url'].replace('https:','').replace('http:','').rstrip('/'):o['key'] for x in a.arr for o in x['obs'] if 'jalan.net' in o['url']}
out={}
for page,m in records():
 if m.get('status')!=200 or f'www.jalan.net/kankou/{pr}0000/' not in m['url']:continue
 doc=get(page.stem[:7])
 if doc is None:continue
 for el in doc.xpath('//h3[contains(@class,"item-name")]/a[@href]'):
  up=el.getparent().getparent()
  def f(cls):return ''.join(y.text_content() for y in up.xpath('.//*[contains(@class,"'+cls+'")]')).strip()
  count=re.search(r'([0-9,]+)件',f('reviewCount')); stars=re.search(r'[0-9][.][0-9]',f('reviewPoint'))
  if not (count and stars):continue
  n=int(count[1].replace(',',''));r=float(stars[0]); name=' '.join(el.text_content().split())
  url=el.get('href').rstrip('/'); addr=' '.join(f('item-categories').split())
  if url in raw:continue
  if z=='ky' and '京都市' not in addr or z=='os' and '大阪市' not in addr:continue
  if n<60:continue
  out[url]=(name,n,r,addr[:36],m['url'])
with open(z+'.jalan_unmatched.tsv','w')as fh:
 for url,(name,n,r,adr,origin) in sorted(out.items(), key=lambda x:-x[1][1]):
  print(name,r,n,adr,url,origin,sep='\t',file=fh)
  if n>=100 and r>=4.1:print(name[:32],r,n,adr[:16])
print('missing',len(out))
