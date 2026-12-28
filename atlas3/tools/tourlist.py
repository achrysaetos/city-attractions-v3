"""Find location-specific program* evidence on public Viator listings. Ignore ticket sales and unrelated reviews."""
import json
from visitprograms import *
from tourfacts import details
def record(t):
 base=details(t)
 title=base['name']
 for a in t.xpath('//script[@type="application/ld+json"]'):
  try:x=json.loads(a.text.strip())
  except Exception:continue
  if isinstance(x,dict):x=x.get('@graph')or[x]
  for z in x:
   if not isinstance(z,dict)or 'aggregateRating'not in z:continue
   base['mark']=[z.get('@type',''),z.get('name',''),z['aggregateRating']]
 s=clean(' '.join(t.xpath('//body//text()[not(ancestor::script)and not(ancestor::style)]')))
 i=s.find(title)
 if title and i>=0:base['first']=s[i:i+135].split('from $')[0]
 base['method']=list(dict.fromkeys(m[0][:110] for m in re.finditer('(?:total review count|Overall rating based on|Based on Viator|reviews by (?:Viator|Tripadvisor)|(?:[0-9,]+) reviews .{0,15}(?: Viator| Tripadvisor)|[0-5][.][0-9] [0-9,]+ reviews)(?: .{0,100}?(?:Tripadvisor|Viator) (?:reviews|travelers))?',s,re.I)))[:4]
 return base
def correct(t):
 # Capture the review method visible on a program page before narrowing the DOM for logistical verification.
 title=clean(' '.join(t.xpath('//h1//text()')))[:115]
 s=clean(' '.join(t.xpath('//body//text()[not(ancestor::script or ancestor::style or ancestor::noscript or ancestor::svg)]')))
 frag=[]
 for m in re.finditer(r'(?:total review count|overall rating based on|based on Viator|reviews by (?:Viator|Tripadvisor)|Viator and Tripadvisor|of [0-9,]+ reviews|[0-5][.][0-9] [0-9,]+ reviews)',s,re.I):
  frag.append(s[max(0,m.start()-38):m.end()+66])
 marks=[]
 for a in t.xpath('//script[@type="application/ld+json"]'):
  try:x=json.loads(a.text.strip())
  except Exception:continue
  if isinstance(x,dict):x=x.get('@graph')or[x]
  for z in x:
   if not isinstance(z,dict)or 'aggregateRating'not in z:continue
   marks.append([z.get('@type',''),z.get('name',''),z['aggregateRating']])
 base=details(t)
 base['marks']=marks[:3]
 base['ratingSource']=list(dict.fromkeys(frag))[:5]
 return base
def run(terms):
 cli=Client(9.6,allow=['www.viator.com'])
 for token in terms:
  page,i=token.split('+',1)
  url=read('raw/program/v-'+page+'.json')['urls'][int(i)]
  assert '/tours/'in url,url
  p=url.split('-')[-1]
  f=Path('raw/activities/'+p+'.json')
  d=cli.get(url,f,correct)
  if cli.blocks:break
  print(token,p,d.get('name','')[:51],d.get('marks',[])[:1],d.get('ratingSource',[])[:1],flush=True)
if __name__=='__main__':run(sys.argv[1:])

