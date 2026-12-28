"""Get names and links, not sales ranks or ticket ratings, from public visitor booking guides."""
from public import *
from urllib.parse import urljoin,urlparse
K='https://www.klook.com'
def parse(t):
 links=[];places=[];seen=set()
 for a in t.xpath('//a[@href]'):
  n=clean(a.text_content())
  s=urljoin(K,a.get('href').split('?')[0].split('#')[0])
  if s in seen or not s.startswith(K+'/'):continue
  if any(p in s for p in ('/destination/','/activity/','/search/')):
   seen.add(s)
   if '/activity/'in s:
    title=clean(' '.join(a.xpath('.//h3//text()|.//h2//text()'))) or clean(a.get('title'))or (a.xpath('.//img/@alt')or[''])[0]
    title=clean(title)or re.split('★|[0-5]?[.][0-9] ?\\(|From US\\$|Booked|Book now|Instant confirm|Bestseller|Free cancellation',n)[0]
    places.append((title[:100],s))
   else:links.append((n[:70],s))
 h=clean(' '.join(t.xpath('//title/text()')))[:110]
 more=list(dict.fromkeys(q for q in re.findall(r'/(?:[a-z]{2}(?:-[A-Z]{2})?/)?destination/(?:c\d+|co\d+)-[a-z-]+/',html.tostring(t,encoding='unicode'))))
 return dict(title=h,shows=places,links=links,slugs=more[:230])
def urls():
 d=read('raw/references/a616249cb548e32.json')
 home={c:next((u for title,u in d['nav']if re.search('/c[0-9]+-'+n.lower().replace(' ','-')+'/$',u)),'') for c,n in names.items()}
 home['CN']=K+'/destination/co1020-mainland-china/'
 home['SG']=K+'/destination/co1015-singapore/'
 return home
def run(phase=0):
 cli=Client(7.5,allow=['www.klook.com'])
 home=urls()
 def visit(x,url):
  o=cli.get(url,f'raw/public/{x}.program.json',parse)
  if cli.blocks:raise SystemExit()
  print(x,len(o.get('shows',[])),len(o.get('links',[])),o.get('title','-')[:66],flush=True)
  return o
 if phase==0:
  for code in ['CN','SG']:
   o=visit(code,home[code])
   print([y for y in o.get('slugs',[])if re.search('singapore|shenzhen',y)][:7],flush=True)
   for _,u in o.get('links',[]):
    for key in ['sg','sz']:
     if re.search('/c[0-9]+-'+names[key].lower()+'/$',u):home[key]=u
  for c in names:
   if home[c]:visit(c,home[c])
 if phase==1:
  for c in names:
   old=Path(f'raw/public/{c}.program.json')
   if not old.is_file():continue
   o=read(old);link=next((url for label,url in o['links']if url.endswith('/1-things-to-do/')and names[c].lower().replace(' ','-')in url),None)
   if link:visit(c+'-more',link)
if __name__=='__main__':
 if '--fetch'in sys.argv:run(int(sys.argv[2]))
 elif '--add'in sys.argv:
  cli=Client(7.5,allow=['www.klook.com'])
  for pair in sys.argv[2:]:
   x,s=pair.split('=',1)
   o=cli.get(s,f'raw/public/{x}.program.json',parse);print(x,len(o.get('shows',[])),o.get('title','-')[:82],flush=True)
 else:
  for path in sorted(Path('raw/public').glob('*.program.json')):
   o=read(path)
   print(path.stem,len(o['shows']),' | '.join(v.split('/activity/')[-1].split('-',1)[-1][:24]for n,v in o['shows'][:16]))

