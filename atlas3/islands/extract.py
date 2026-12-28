from harvest import *
from collections import defaultdict,Counter
import csv
def metas(domain=None):
 for p in sorted(cache.glob((domain or '*')+'/*.json')):
  m=json.loads(p.read_text())
  if m.get('code')==200:yield m
def node_text(a):return clean(' '.join(a.itertext()))
def tatable():
 seen=defaultdict(dict)
 for m in metas('www.tripadvisor.com'):
  url=m['url'];match=re.search(r'Attractions-g(\d+)-Activities',url)
  if not match:continue
  c=next((c for c,(g,n) in ta.items() if g==match.group(1)),None)
  if not c:continue
  d=tree(fetch(url)[1]);cards=d.xpath('//article[.//*[@data-automation="bubbleReviewCount"]]|//a[@data-automation="poiGalleryCard"]')
  for a in cards:
   if a.tag=='a':
    link=a.get('href');label=a.get('aria-label','');name=label.rsplit(', ',1)[0];types=label.rsplit(', ',1)[-1]
   else:
    names=[(node_text(aa),aa.get('href')) for aa in a.xpath('.//a[@href]') if re.match(r'^\d+\.\s',node_text(aa))]
    if not names:continue
    name,link=names[0];ts=a.xpath('.//header/following-sibling::*[1]/*[1]/*[1]/*[1]')
    types=node_text(ts[0]) if ts else ''
    if len(types)>90:types=''
   v=a.xpath('.//*[@data-automation="bubbleReviewCount"]');r=a.xpath('.//*[@data-automation="bubbleRatingValue"]')
   if not link or len(v)!=1 or len(r)!=1:continue
   mt=re.search(r'/Attraction(Product|_)Review-g\d+-d(\d+)-',link)
   if not mt:continue
   isprod=mt.group(1)=='Product';key=('p' if isprod else 't')+mt.group(2)
   vol=node_text(v[0]).strip('()').replace(',','')
   if not vol.isdigit():continue
   stars=float(node_text(r[0]));vol=int(vol)
   name=re.sub(r'^\d+\.\s*','',name);types=['Bookable activity'] if isprod else [t.strip() for t in types.split('•') if t.strip()]
   obj=dict(key=key,name=name,native='',r=stars,v=vol,url=urljoin(url,link.split('#')[0]),date=m['date'],cat=types,kind='s',lat=None,lon=None,addr='',listpage=m.get('final',url))
   if isprod:obj.update(source='Tripadvisor · activity',platform='t')
   if key not in seen[c] or vol>seen[c][key]['v']:seen[c][key]=obj
 for c,vals in seen.items():
  x=json.load(open('../screen/'+c+'.json'));old={q['key']:d for d in x for q in d['obs']}
  hits=sorted([o for k,o in vals.items() if k not in old],key=lambda o:-o['v'])
  json.dump(hits,open(c+'.ta.json','w'),ensure_ascii=False,indent=1)
  with open(c+'.ta.tsv','w') as f:
   for o in hits:f.write('\t'.join([o['key'],str(o['r']),str(o['v']),o['name'],' '.join(o['cat'])])+'\n')
  print(c,len(vals),len(hits),'100+',Counter(o['key'][0] for o in hits if o['v']>=100))
def trec():
 places={}
 for m in metas('www.travel.taipei'):
  if '/attraction/' not in m['url']:continue
  for name,u in links(m['url']):
   if '/en/attraction/details/' not in u:continue
   n=clean(re.sub(r'\s+(([A-Z][a-z]+day：.*)?\d+[\.\d]*k?)$','',name))
   if not n:continue
   if u not in places or len(places[u])>len(n):places[u]=n
 print('Taipei',len(places))
 with open('tw.travel.tsv','w') as f:
  for u,n in sorted(places.items(),key=lambda p:p[1]): print(u.rsplit('/',1)[-1],n,u,sep='\t',file=f)
def hrec():
 doh={}
 for m in metas('www.discoverhongkong.com'):
  url=m['url'];d=tree(fetch(url)[1])
  for s in d.xpath('//script/text()'):
   if not s.strip().startswith('window.prepareDataContainer(') or not '{' in s:continue
   try:js=json.JSONDecoder().raw_decode(s[s.find('{'):])[0]
   except Exception:continue
   for item in js.get('items') or ():
    name=clean(item.get('title'));link=item.get('pageUrl','')
    if not name or not link:continue
    doh[link]=[name,link,clean(item.get('description')),url]
 print('HK',len(doh))
 with open('hk.travel.tsv','w') as f:
  for row in sorted(doh.values()):print(*row,sep='\t',file=f)
def stext(url):
 d=tree(fetch(url)[1])
 def flatten(obj,key=''):
  if isinstance(obj,list):
   for e in obj:yield from flatten(e,key)
  if isinstance(obj,dict):
   for k,v in obj.items():yield from flatten(v,k)
  if isinstance(obj,str) and obj and key.endswith('_t') and not re.search(r'alt|label|button|color',key,re.I):
   val=clean(html.fromstring('<div>'+obj+'</div>').text_content())
   if val:yield val
 out=[]
 for el in d.xpath('//*[@aem-data]'):
  if el.tag in ('stb-main-navigation','stb-footer','stb-explore-more','stb-map-description'):continue
  try:obj=json.loads(el.get('aem-data'))
  except:value=None;continue
  out.extend(flatten(obj))
 return ' / '.join(dict.fromkeys(out))
def srec():
 with open('sg.travel.tsv','w') as f:
  for i,m in enumerate(sorted(metas('www.visitsingapore.com'),key=lambda m:m['url'])):
   u=m['url'];print(i,u,stext(u),sep='\t',file=f)
if __name__=='__main__':
 for name in sys.argv[1:] or ('tatable','trec','hrec','srec'):globals()[name]()
