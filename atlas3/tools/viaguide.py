"""Supplementary named activity discovery, plain public titles and visible ratings."""
from visitprograms import *
import html as entities
source={"ky":"Kyoto/d332","sh":"Shanghai/d325","ty":"Tokyo/d334","os":"Osaka/d333","sz":"Shenzhen/d27516","bj":"Beijing/d321","tw":"Taipei/d5262","hk":"Hong-Kong-SAR/d35959","sg":"Singapore/d18"}
areas={"class":"Classes-and-Workshops/g26051","food":"Food-Tours/g6-c80","cook":"Cooking-Classes/g6-c19","stage":"Shows-Concerts-and-Sports/g11","cycle":"Bike-and-Mountain-Bike-Tours/g16-c55"}
def discover(t,show=False):
 leads={}
 for link in t.xpath('//a[@href]'):
  u=urljoin(prefix,link.get('href').split('?')[0])
  if not u.startswith(prefix+'/tours/') or not re.search('/d[0-9]+-[a-zA-Z0-9]+/?$',u):continue
  rid=u.split('-')[-1].strip('/')
  if leads.get(rid,{}).get('n'):continue
  text=clean(link.text_content())
  d=dict(url=u,label='',r=None,n=None)
  # Pick only numerical pairs on the same visible card.
  for elem in [link,*list(link.iterancestors())[:4]]:
   hrefs=set(a.get('href').split('?')[0]for a in elem.xpath('.//a[@href]')if '/tours/'in a.get('href'))
   if len(hrefs)>1:break
   text=clean(elem.text_content())
   h=clean(' '.join(elem.xpath('.//h2//text()|.//h3//text()|.//h4//text()')))
   if h:d['label']=h[:147]
   if not h:
    h=clean(' '.join(elem.xpath('.//img/@alt')));d['label']=h[:147]
   vis=clean(' '.join(elem.xpath('.//text()[not(ancestor::style or ancestor::script)]')))
   scores=[a for a in re.finditer(r'\b([1-5]\.[0-9])\s*\(\s*([0-9,]+)\s*\)',vis)]
   if len(scores)==1:
    a=scores[0]
    d.update(n=int(a[2].replace(',','')),r=float(a[1]))
    if not d['label']:d['label']=re.sub(r'^(.*?)(?:[.]{3} More )?(?:[0-9]+ ){4,}','',vis[:a.start()])[-145:]
    break
   if show and len(leads)==0:print('sample',elem.tag,elem.get('class'),vis[-220:])
  leads[rid]=d
 return dict(title=clean(' '.join(t.xpath('//title/text()')))[:120],items=leads)
def link(c,group):
 n,code=source[c].split('/')
 if group=='all':return prefix+'/'+n+'/'+code+'-ttd'
 gran,i=areas[group].split('/')
 return prefix+'/'+n+'-tours/'+gran+'/'+code+'-'+i
def scan(cases,live):
 cl=Client(10.5,allow=['www.viator.com'])
 Path('raw/viaguide').mkdir(parents=True,exist_ok=True)
 for v in cases:
  c,k=v.split('.')
  url=link(c,k)
  path=Path('raw/viaguide/'+v+'.json')
  if not path.is_file()and not live:continue
  result=cl.get(url,path,lambda t:discover(t,'--test'in sys.argv))
  if cl.blocks:break
  if not result:continue
  lst=result.get('items',{});num=sum(bool(d['n'])for d in lst.values())
  print(v,len(lst),num,'high',sum((d['n']or 0)>=100 for d in lst.values()),result['title'][:54],str(next(iter(lst.values()),{}).get('label'))[:28],flush=True)
  if live and len(lst)>=10 and not num:break
if __name__=='__main__':
 cases=[s for s in sys.argv[1:]if not s.startswith('--')]
 scan(cases or [c+'.'+k for k in ['all',*areas]for c in source],'--fetch'in sys.argv)

