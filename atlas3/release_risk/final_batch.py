"""Last batch from existing public captures. No network. Run after guide_links.py.
Join files concern observations already in the starting pool. Never import these twice."""
from jp_extra import *
from collections import defaultdict
import gzip
current=Path(__file__).resolve().parent
frozen=json.loads((root/'builds/Preview9c.html').read_text().split('<script id="data" type="application/json">')[1].split('</script>')[0])['cities']
existing="""sg w441548 t10826631 The Google directory entry names Fat Prince at 48 Peck Seah Street and links to this Tripadvisor identifier. Tripadvisor uses the name The Prince at 48 Peck Seah Street. The restaurant’s own current site confirms Fat Prince at 48 Peck Seah Street, Singapore 079317.
sg w410532 c134011252 皇家信天翁号 is the named Royal Albatross tall ship at the same Sentosa berth. The observation concerns the vessel.
ty w116956 t561631 The Tripadvisor listing names the Bank of Japan Currency Museum in Chuo at the same Nihonbashi site. The observation concerns the museum, separately from the bank.
os d19123679 t34586999 Kitashinchi Hakko at 1-2-31 Dojima. Both sources identify the first floor of Ogawa No. 2 Building.
bj c15176752 t11835496 The Bird’s Nest shop is on B1 of Xin’ao Shopping Mall at 9 Hujing East Road, also the precise address on the Xiao Diao Li Tang Xin’ao card.
sz c140784214 t34693520 The named Shenzhen Natural History Museum card is filed under Natural History Museums. The location comes from the Ctrip observation."""
jalan="""os w119408 j109735918 The complete shrine name 難波八阪神社 and Namba area identify this famous lion stage.
os d18921845 j3675798109 The Miracle World listing identifies the immersive attraction in Osaka’s Chuo ward.
os kl86721 j3517837296 The named SAORI Toyosaki Nagaya handweaving studio is listed for weaving.
ty kl47399 j1228352911 The Taito ward listing identifies Edo kiriko glass cutting at Sokichi.
ty v463495P1 j1358136519 The Japanese title names the Kaguwa show in Asakusa.
ky w125611 j1639972127 The Incline is listed as an industrial heritage site in Higashiyama, Kyoto. Its title and district distinguish the Keage rail incline from boat rides elsewhere on the canal."""
operator="""ty w1251745 t25135897 atlas2/raw/wl/ty-toshima/6219.json japan/public/8fff51524e3a969f94fe.html.gz https://www.craftbeers.tokyo/tap-growler-shimokitazawa The Shimokitazawa branch page points to this Tripadvisor record for Tap and Growler in Kitazawa.
ty w1410298 t15074374 atlas2/raw/wl/ty-taito/16865.json japan/public/0886e827f1bb49ff5bd8.html.gz https://www.yadorigicafe.com/ The café’s own site identifies the Tripadvisor profile of Yadorigi Cafe and Restaurant, Taito.
sg w2224743 t17323529 atlas2/raw/wl/sg/1532753.json islands/cache/thegogijip.com/1bc940754e2b2ddb2f6a.gz https://thegogijip.com/ The 33 Tras Street operator links to the same Tripadvisor listing as the Wanderlog card."""
guide="""ty w126940 t4045009 atlas2/raw/wl/ty-chuo/104411.json books/ty/downloads/b0fbea22fc5d.html.gz https://trulytokyo.com/tsukiji/ G349 links Tsukiji’s Namiyoke Inari-jinja Shrine by name to this Tripadvisor listing. The Wanderlog Chuo card for the same shrine provides the rating and count. Its address is 6-20-37 Tsukiji.
sg w121140 t1146830 atlas2/raw/wl/sg/1513119.json books/sg/downloads/063539f09f60.html.gz https://thetravelintern.com/singapore-food-guide/ The independent dining guide links to the listing named Old Airport Rd Food Centre. The Wanderlog card for the centre at 51 Old Airport Road reports the Tripadvisor rating and count."""
def archive(c):
 return {o['key']:o for o in load(f'archive/{c}.json')['records']}
def main():
 joins=defaultdict(list);adds=defaultdict(list);docts=defaultdict(list);log=[]
 @lru_cache
 def old(c):return archive(c)
 def note(c,k,o,what,why):
  x=next((r for r in frozen[c]['rows']if r['key']==k),None)
  q=[dict(key=p['key'],platform=p['type'],v=p['reviews'],r=p['rating'])for p in x['proof']]if x else [old(c)[k]]
  assert o['platform']not in {p['platform']for p in q}
  q.append(o)
  val=sum(z['r']*math.sqrt(z['v']) for z in q)/sum(math.sqrt(z['v']) for z in q)
  g=x['group']if x else'F'
  a=evaluate(c,g,q);new=a or 'Below'
  oldname=x['name']if x else'Fat Prince'
  print(c,k,o['key'],what,x['band']if x else'Below',new,round(val,8))
  log.append([c,k,o['key'],what,oldname,o['r'],o['v'],new,'%.10f'%val,why])
  docts[c].append([g,oldname,o.get('listpage')if o['source']=='Tripadvisor via Wanderlog'else o['url'],'2026-12-27' if o['source']=='Tripadvisor via Wanderlog' else o['date'],why,k+' '+o['key']])
 for line in existing.splitlines():
  c,k,t,why=line.split(' ',3)
  o=old(c)[t]
  if c=='sg'and k=='w441548':
   w=next(x for x in load('../atlas2/raw/wl/sg/1510011.json')['rows'] if x['id']==441548)
   assert 't'+str(w['tripadvisorLocationId'])==t
   assert '48 Peck Seah Street, Singapore 079317' in Path('prince.txt').read_text()
  joins[c].append([k,t]);note(c,k,o,'join',why)
 for line in jalan.splitlines():
  c,k,t,why=line.split(' ',3)
  o=initial(c)[t].copy();o.pop('location',None);o.pop('region',None);o.pop('tags',None)
  o.update(addr='',lat=None,lon=None,platform='j',source='Jalan',joint=k)
  assert not o.get('linked')
  adds[c,'last'].append(o);note(c,k,o,'last',why)
 for bucket,lines in [('last',operator),('guide',guide)]:
  for line in lines.splitlines():
   c,k,t,obs,confirm,site,why=line.split(' ',6)
   v=load(root.parent/obs);z=next(y for y in v['rows']if 'w'+str(y['id'])==k)
   raw=gzip.open(root/confirm,'rt',errors='ignore').read()
   link=re.search(r'https?://www\.tripadvisor\.[a-z.]+/[^"<> ]*-d'+t[1:]+r'-[^"<> ]+',raw)[0]
   assert 't'+str(z['tripadvisorLocationId'])==t
   a=next(r for r in frozen[c]['rows']if r['key']==k)
   p=next(p for p in a['proof']if p['key']==k)
   assert (z['rating'],z['numRatings'])==(p['rating'],p['reviews'])
   o=dict(name=z['name'],key=t,joint=k,kind='t',platform='t',source='Tripadvisor via Wanderlog',date=v['accessed'][:10],r=z['tripadvisorRating'],v=z['tripadvisorNumRatings'],addr=z['address'],cat=z['categories'],url=p['url'],listpage=site,ratingpage=v['url'],lat=z['latitude'],lon=z['longitude'])
   if bucket=='last':o['ownerProof']=link
   adds[c,bucket].append(o)
   note(c,k,o,bucket,why)
 with open('final-ledger.tsv','w')as f:
  w=csv.writer(f,delimiter='\t',lineterminator='\n')
  w.writerow(['city','target','secondary','source_file','visit','stars','reviews','new_band','combined','reason']);w.writerows(log)
 for (c,kind),v in adds.items():Path(f'{c}.{kind}.json').write_text(json.dumps(v,ensure_ascii=False,indent=1)+'\n')
 for i,x in [('join',joins),('discovery',docts)]:
  for c,v in x.items():
   with open(f'{c}.last.{i}.tsv','w')as f:
    csv.writer(f,delimiter='\t',lineterminator='\n').writerows(v)
if __name__=='__main__':main()
