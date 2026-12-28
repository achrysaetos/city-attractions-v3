from twfood import *
def probe(t):
 a=card(t)
 print(a['title'],a['first'][111:439],a['places'][:1])
 for raw in t.xpath('//script[@type="application/ld+json"]/text()'):
  try:
   data=json.loads(raw)
   for x in (data if isinstance(data,list)else [data]):
    if x.get('@type')in ('Organization','WebSite','BreadcrumbList'):continue
    print(x.get('@type'),list(x.keys())[:20],str(x.get('itemListElement'))[:323],str(x.get('aggregateRating'))[:108])
  except:pass
 for n in t.xpath('//script[@id="__NEXT_DATA__"]/text()'):
  try:
   d=json.loads(n)['props']['pageProps']
   print('Public page fields',list(d)[:22])
   for k,v in d.items():
    if isinstance(v,list)and len(v)and type(v[0])==dict:print(k,len(v),list(v[0].keys())[:45])
  except:pass
 for s in a['scoremarks'][:1]:print(s)
 return a
cli=Client(7,allow={'ifoodie.tw'})
for suf in sys.argv[1:]:
 u=urljoin(host,suf);dest='raw/local/probe-'+hashlib.sha1(u.encode()).hexdigest()[:9]+'.json'
 x=cli.get(u,dest,probe)
