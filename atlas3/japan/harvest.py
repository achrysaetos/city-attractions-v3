"""Compile new, individually matched evidence and the first factual checks.
Separate these files from later manual picks, rejections and type corrections."""
from firstlinks import *
from inspectjp import *
from urllib.parse import unquote

identity_extra={
'ty':{'j1103185591':'t12879871','j1905069268':'w126881','j1884199359':'w79988','j2516823189':'w469691','j1323289934':'w4970241','j2159722689':'w424043','j3359135445':'t2015799','j3206227861':'w126910','j2256788408':'w117133','j424083711':'w127319'},
'ky':{'j1363465141':'t1386116'},
'os':{'j3396374901':'w55894','j921339585':'t1407232','j2306093400':'t7115807','c92864':'w126114','c13455929':'t3706524','c13455927':'w860'}}
identity_extra['ky'][jl['ky'][45][0]]='w386699'
# Hold off linking any other lookalikes until individual inspection.
single={
 'ty':{'j3005910939':'E','j1066223338':'E','j1789964541':'S','j4243913954':'S','j3879503012':'E','j977260717':'E','j201402463':'E','j482552579':'E','j4041277758':'A','j2686920263':'E','j2435810860':'S','j2700096935':'E','j814234468':'S','j98694666':'E','j1553931303':'A','j132324007':'E','j1940655949':'E','j1972646832':'S','j3898042611':'A','j2129006233':'A','j2981686759':'S','c22846910':'A'},
 'ky':{'j3614754595':'S','j986115104':'E','j1241325176':'R','j2551530329':'R','j2799945910':'E','j4019835767':'E','j2331153838':'E','t8380300':'E','p33986333':'E','c22950499':'S'},
 'os':{jl['os'][i-1][0]:g for i,g in [(13,'A'),(27,'E'),(30,'E'),(33,'R'),(69,'E'),(70,'E'),(78,'A')]}
}
extra_types={
 'ty':{'w381128':'F','w1014260':'E','w469691':'E','w79988':'R','t2015799':'E','w126910':'E','w127319':'E','w126870':'S','c136007607':'A','t1373795':'A','w118621':'S','w126881':'R','w116875':'X'},
 'ky':{'w368965':'R','t34260803':'E','t33042676':'E','t1386116':'A'},
 'os':{'w126246':'R','w55901':'A','w37121':'R','t8603667':'E','t1407236':'A','t1602614':'X','w853':'E','w55894':'R','t1407232':'E','w126087':'A'}
}
same={
 'ty':[['t1373795','c136007607'],['w394752','w471869'],['w516609','t2004661']],
 'ky':[],
 'os':[['w55820','t6611872']]
}
pin_data={
 'ty':[['t7372434',35.71086387,139.79702607,'https://www.ebisuya.com/branch/asakusa/','The first access map identifies the public rickshaw lane just east of Kaminarimon. The branch office is elsewhere.']],
 'ky':[['t8380300',35.001537,135.758198,osmlink('n4788010522'),'The named dojo matches its own access directions to 528 Hakurakutencho, upstairs across from FamilyMart.'],
 ['t33042676',35.00881630,135.77016270,'https://www.top-rated.online/cities/Kyoto/place/p/14558457/gl%C3%A4nta+Kyoto+Sanjo+Kawaramachi','Building approach only. Glänta shares the street address of 87 Nakajimacho confirmed by CHOYA Sanjo. Its reviews belong to a separate shop.'],
 ['t34260803',35.008734,135.770237,osmlink('n14456660350'),'Named Kyoto Architecture Center office. A specific tour start still requires separate confirmation.']],
 'os':[]}
def detail(o):
 d,t=cached(o['url']);root=tree(o['url'])
 q=root.xpath('//*[@data-lat and @data-lng]');assert q,o['name']
 addr=[compact(e) for e in root.xpath('//tr[.//th[contains(.,"所在地")]]') if len(compact(e))<200]
 o['addr']=(addr[0].split('地図')[0].replace('所在地','').strip() if addr else '')
 o.update(lat=float(q[0].get('data-lat')),lon=float(q[0].get('data-lng')))
 for e in root.xpath('//script[@type="application/ld+json"]'):
  try:v=json.loads(e.text)[0]
  except:continue
  a=v.get('aggregateRating')
  if a and float(a.get('ratingValue',0))>0 and int(a.get('ratingCount',0))>0:
   o.update(v=int(a['ratingCount']),r=float(a['ratingValue']))
   break
def craft(o):
 u=o['url']; t=tree(u);p=unquote(cached(u)[1]).replace('\\','')
 assert '"name":"ZEN Chopsticks Making Workshop Gion Kyoto"' in p
 assert '"centre":{"latitude":34.9988893,"longitude":135.7776402}' in p
 record=next(r for e in t.xpath('//script[@type="application/ld+json"]') if (r:=json.loads(e.text)).get('@type')=='Product')
 assert record['name'].strip()==o['name'].strip() and str(record['aggregateRating']['reviewCount'])==str(o['v'])
 o.update(addr='ZEN Chopsticks Making Workshop Gion Kyoto, Yasaka Koji South, 71-13 Tamamizu, Higashiyama Ward, Kyoto, 605-0851',lat=34.9988893,lon=135.7776402,cat=['Chopstick-making workshop'])
def getlinks(c):
 return {**dict(pairs())[c],**identity_extra[c]}
def supplement(c):
 links=getlinks(c)
 lookup={r['key']:r for r in json.loads(Path(c+'.indexes.json').read_text())}
 lookup.update(json.loads(Path(c+'.ctrip.json').read_text()))
 addon=[]
 for k in [*links,*single[c]]:
  o=lookup[k]
  assert not o.get('linked'),o
  o.pop('location',None)
  if k[0]=='j' and paths(o['url'])[1].exists():detail(o)
  elif k[0]=='p':craft(o)
  elif k=='t8380300':
   o.update(addr='528 Hakurakutencho, second floor, Shimogyo Ward, Kyoto',cat=['Specialty shop','Ninja lessons'])
  if 'lat' not in o:o.update(lat=None,lon=None)
  o.setdefault('addr','')
  o.update(joint=links.get(k,k))
  addon.append(o)
 return addon
def decisions_from_edit(c):
 from review import codes
 get=codes(c)
 def parse(ext):
  p=Path('edit',c+'.'+ext)
  return [r.split('#')[0].split() for r in (p.read_text().splitlines() if p.exists() else []) if r.split('#')[0].strip()]
 types={get.get(k,k):g for g,*ks in parse('type') for k in ks}
 links=[[get.get(key,key)for key in group]for group in parse('merge')]
 return types,links
def compile():
 import sys
 for c in cities:
  if Path(c+".frozen").exists() and c not in sys.argv[1:]:continue
  print(c)
  cl=[line.split('|') for line in Path('knownclosures').read_text().splitlines() if line.startswith(c+'|')]
  supp=supplement(c)
  extra_key=Path(c+'.more.json')
  if extra_key.exists():supp+=json.loads(extra_key.read_text())
  assert len(supp)==len({q['key'] for q in supp})
  dump(c+'.add.json',supp)
  decisions={**single[c],**extra_types[c],**{k:g for ks,g in rows(c+'.extra.types',True)for k in ks.split()}}
  more,links=decisions_from_edit(c)
  decisions.update(more)
  tab(c+'.types.tsv',decisions.items())
  tab(c+'.status.tsv',[[k,'closed',u,reason]for city,g,n,ks,u,reason in cl for k in ks.split()]+rows(c+'.extra.status',True))
  tab(c+'.join.tsv',same[c]+links+rows(c+'.extra.join',True))
  tab(c+'.pins.tsv',pin_data[c]+rows(c+'.extra.pins',True))
  note=[]
  for city,g,n,keys,u,why in cl:
   d,_=cached(u);note.append([g,n,u,d['date'],why,keys])
  for code in ['discover','walks','food','details']:
   for row in rows(c+'.'+code,True):
    g,n,u,why,keys=row
    if u in {s['key'] for s in supp}:
     r=next(s for s in supp if s['key']==u);u=r['url']if paths(r['url'])[1].exists()else r['listpage']
    d,_=cached(u);note.append([g,n,u,d['date'],why,keys])
  note+=rows(c+'.shared',True)
  for g,n,u,d,why,keys in note:
   assert g in 'ASFRE' and not re.search('[:;]',why),why
   assert u.startswith('https://')
  tab(c+'.discovery.tsv',note)
  print('Supplements',len(supp),'discovery',len(note))
if __name__=='__main__':compile()
