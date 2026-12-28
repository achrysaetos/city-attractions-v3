from guide import *
def parse(t):
 b=clean(' '.join(t.xpath('//body//text()[not(ancestor::script|ancestor::noscript|ancestor::style)]')))
 labels=[];cards=[];config=[]
 for z in t.xpath('//*[@aem-data]'):
  if 'pill'not in z.tag:continue
  def walk(q):
   if type(q)==list:
    for r in q:walk(r)
   elif type(q)==dict:
    vals={k: v for k,v in q.items() if type(v)==str and len(v)<152 and not re.search(r'bg|image|img|svg|icon|color|#|\.png|\.jpg|mobile',k+v,re.I)}
    if len(vals)>0:cards.append(vals)
    for e in q.values():walk(e)
  walk(json.loads(z.get('aem-data')))
 for el in t.xpath('//script'):
  s=el.text or ''
  if len(s)<15000:continue
  if 'the-big-buddha'in s or 'peak-tram'in s or 'Ocean Park'in s or 'Big Buddha'in s:
   z=re.search(r'peak-tram|Ocean Park|the-big-buddha|Big Buddha',s)
   if z:print('occurrence',z.start(),len(s),s[max(0,z.start()-90):z.start()+120],flush=True)
   print('label keys',Counter(re.findall('"([a-zA-Z_]{2,32})" *:',s)).most_common(28),flush=True)
   for key,v in re.findall(r'"((?:[^"]{0,12})?(?:name|title|url|label))" *: *"([^"]{2,142})"',s,re.I):
    if len(key)>30 or re.search('image|file|logo|thumbnail|/dam/|.jpg|.png',key+v,re.I):continue
    if [key,v] not in labels:labels.append([key,v])
 # Only public named entities from visible navigation & first numbered highlights
 if 'Shenzhen Attractions'in b:
  i=b.find('Top 5 Shenzhen');segment=b[i:i+3800]
  hits=re.findall('[1-5] *([A-Z][a-zA-Z -]{2,60}?) *Highlights',segment)
  print('Shenzhen',hits,flush=True)
  if len(hits)<5:
   print([segment[max(0,m.start()-58):m.start()+10]for m in re.finditer('Highlights',segment)][:5],flush=True)
  config=hits
 else:config=b[:254]
 return dict(labels=labels[:750],cards=cards,lead=config)
f=Client()
for c in ['sg','hk','sz']:
 d=f.get(homes[c],Path('raw/public')/(c+'.cards.json'),parse)
 print(c,'cards',len(d.get('cards',[])),len(d.get('labels',[])),flush=True)

