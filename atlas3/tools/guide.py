from public import *
from urllib.parse import urljoin
C='https://www.travelchinaguide.com'
J='https://www.japan-guide.com/e/'
homes={'sh':C+'/attraction/shanghai/','bj':C+'/attraction/beijing/','sz':C+'/attraction/guangdong/shenzhen/','ty':J+'e2164.html','ky':J+'e2158.html','os':J+'e2157.html','hk':'https://www.discoverhongkong.com/eng/explore/attractions.html','tw':'https://www.travel.taipei/en/attraction/','sg':'https://www.visitsingapore.com/see-do-singapore/'}
def guide(t):
 for a in t.xpath('//script|//style|//noscript|//svg'):a.drop_tree()
 rows=[];title=' '.join(t.xpath('//title/text()'))
 for v in t.xpath('//h1|//h2|//h3|//h4|//a[@href]'):
  if v.tag=='a':
   label=clean(v.text_content())or clean(v.get('title'))or (v.xpath('.//img/@alt')or[''])[0]
   u=v.get('href')
   if u.startswith(('javascript:','mailto:','tel:','data:','#'))or len(u)>500:continue
   if label and len(label)<500:rows.append([v.tag,label[:120],u])
  else:
   label=clean(v.text_content())
   if label:rows.append([v.tag,label[:120],''])
 return dict(title=clean(title),guide=rows)
def first():
 f=Client()
 for c in names:
  x=f.get(homes[c],Path('raw/public')/(c+'.index.json'),guide)
  print(c,x.get('title'),len(x.get('guide',[])),flush=True)
if __name__=='__main__':first()
