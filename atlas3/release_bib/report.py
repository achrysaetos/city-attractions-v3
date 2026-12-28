"""Bib Gourmand branch review of the three preserved city inventories. Run after guide export."""
from inspect_bib import *
import hashlib, tempfile, sys, os, subprocess, shutil
if not __debug__:
 raise SystemExit('Use python without -O for the report checks.')
DEST=HERE/'data'
temp=tempfile.TemporaryDirectory(dir=HERE,prefix='recheck-')
D=Path(temp.name)
def safe(v):
 s='' if v is None else str(v).strip()
 if any(ord(ch)<32 for ch in s):
  s=' '.join(s.split())
 return "'"+s if ud.normalize('NFKC',s).lstrip(' \u200b\u200c\u200d\ufeff').startswith(('=','+','-','@')) else s
def emit(name,header,rows):
 with (D/(name+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f,quoting=csv.QUOTE_ALL)
  w.writerow(header.split('|'))
  for row in rows:
   assert len(row)==len(header.split('|')),(name,row,len(row),header)
   w.writerow(map(safe,row))
 print(name,len(rows))
assert Counter(r['Match']for r in orig.values())==dict(direct=83,gap=114,related=3,possible=3)
assert sum(bool(r['Directly selected IDs'])for r in orig.values())==9
assert all(r['Candidate links']in P for r in orig.values()if r['Match']=='direct')
assert all(r['Directly selected IDs']in F for r in orig.values()if r['Directly selected IDs'])
E={c+'-'+k:v for c in city for k,v in js(HERE/f'{c}.extra.json').items()}
GEO={k:v for c in city for k,v in js(HERE/f'{c}.geo.json').items()}
tags=js(HERE/'osm_pins.json')
regs={r['Guide ID']:r for r in load('release_guides/data/Register.csv')}
mic={r['url']:r for c in city for r in js(f'islands/{c}.michelin.json')if r['label']=='BIB_GOURMAND'}
for k,b in B.items():
 assert orig[k]['Entry']==b['name'] and orig[k]['Reference']==b['url']and orig[k]['List page']==b['listpage']
 q=mic[b['url']]
 assert q['lat']==b['lat'] and q['lon']==b['lon']
# Only text fields on public result cards are used. Card access and control compilation dates can differ.
district={}
for p in sorted((ROOT/'islands/cache/guide.michelin.com').glob('*.json')):
 meta=js(p)
 if meta['code']!=200 or 'restaurants'not in meta['url']:continue
 doc=html.fromstring(gzip.open(p.with_suffix('.gz')).read().decode())
 for item in doc.xpath('//*[@data-dtm-id][@data-dtm-district]'):
  if item.get('data-dtm-distinction')=='bib':district[item.get('data-dtm-id')]=item.get('data-dtm-district','')
# Links identify a name, a competing branch or a spelling. They never add a vote to the guide study.
context=defaultdict(list)
for l in (HERE/'context.tsv').read_text().splitlines():
 k,*ids=l.split()
 for i in ids:
  m=k[:2]+'-G'+i
  assert m in M and M[m]['City']==orig[k]['City'] and orig[k]['Match']!='direct'
  context[k].append(m)
other={'hk-G022.03','hk-G400.08','hk-G198.07','hk-G440.03','sg-G389.09','sg-G389.54','sg-G389.106','sg-G013.17','sg-G454.09','sg-G559.07','sg-G389.222','sg-G416.09'}
multi={'hk-G082.09','hk-G074.15','hk-G074.10'}
conflict={'sg-G013.09'}
loclinks={
'twM03':'n11399013130','twM05':'n9682731193','twM09':'n7699488166','twM13':'n10690244497','twM26':'w831758855','twM31':'n7800500952',
'hkM31':'n4817369922','hkM32':'n6788818057','hkM44':'n4860226231','hkM45':'n4855903938','hkM60':'n6028872085','hkM63':'n13005944730','hkM67':'n9025837099',
'sgM01':'n5350998122','sgM04':'n3819249067','sgM31':'n6259546862','sgM33':'n6326886132','sgM35':'n11167054405','sgM36':'n5344390622','sgM72':'n7773247371','sgM79':'n4748218052','sgM87':'n9404161118','sgM90':'n14078135701','sgM92':'n9653635124'}
def osm(k):
 p=loclinks.get(k)
 if p:
  dist0,point=next((d,r)for d,r in GEO[k]if r[0]==p)
  use='Venue name'
 else:
  s=next(((d,r)for d,r in GEO.get(k,[])if d<=45 and k.startswith('sg')and ('Food Centre'in r[3]or 'Hawker Centre'in r[3]or 'Food Center'in r[3])),None)
  if s is None:return ['']*8
  dist0,point=s
  use='Nearby centre only'
 p,lat,lon,name,en=point[:5]
 info=tags.get(p,{})
 addr=' '.join(info[t]for t in ('addr:housenumber','addr:street','addr:unit','addr:postcode')if t in info)
 link='https://www.openstreetmap.org/'+('node'if p[0]=='n'else'way')+'/'+p[1:]
 return [use,name,en,addr,lat,lon,dist0,link]
# Every rating below is an observed pair. Active evidence rows are repeated only for branch comparisons.
# These roles are local to the supplement and carry no weight in the published atlas.
props={
'twM36':('c151197316','Ctrip and tw-G033.03 give 有有1969 at 48 Liaoning Street in Zhongshan. Taipei Travel Geek links the Bib entry to No. 48 in tw-G105. A single Ctrip review is insufficient.'),
'hkM17':('d20455315','The Google directory names the Tai Wai branch explicitly and places it in Sha Tin District. Its 4.2 stars miss every lead rating minimum.'),
'hkM31':('d21380304','The new directory listing specifies Fuk Wing Street. The Michelin page and the map give 82 Fuk Wing Street. The original visitor record covers 48 Kweilin Street. The new branch has 4.0 stars.'),
'hkM45':('c11745839','石记厨房 at 17 Ngan Mok Street matches 石記廚房 at 15–17 on the map, 13 m from the Bib pin. The Ctrip panel has 13 reviews at 3.0.'),
'sgM87':('c56422183','Ctrip and the map identify 57 South Bridge Road. The map point is 11 m from the Bib pin. Even if the separate 4.4 / 1.4K Google listing covers this branch, Ctrip has 8 reviews. Agreement needs 100 on each platform and Standard needs 4.5 stars.')}
likely={'hkM63':('d20440378','The map point and hk-G089.11 agree on 6/F, 8 Lyndhurst Terrace. The Google index has the same name and no street. Even if linked, 4.6 / 213 misses both Exceptional thresholds and the Standard count.'),
'sgM36':('d16282175','The map point and sg-G129.03 agree on 2 Jalan Ayer. The Google index has the name and no street. Its 4.0 is below all four lead floors.'),
'sgM92':('d3650039','The map locates Yhingthai Palace at 36 Purvis Street. The Google index omits the street. Even with a link, 4.4 / 676 falls short on volume.')}
unsure={'hkM03':('d2220714','Bayi is a plausible spelling. The index identifies Hong Kong Island without a street and cannot resolve the outlet.'),
'hkM32':('d14655094','The Happy Valley address in hk-G198.07 conflicts with the Wan Chai map point. The index gives no street and cannot resolve the site.'),
'hkM65':('c11740930','Ctrip and Tripadvisor agree on Whampoa units 102–103 and 105. The Tripadvisor point is over 200 m away. Other branches exist and the Google index gives no street.'),
'twM13':('t6439941','人和園 appears by the control pin. The Tripadvisor address is 16 Jinzhou Street, an alternate site. The local dining directory gives 112 Zhongshan North Road, Section 2.'),
'twM26':('t4568898','Songzhuyuan is a plausible reading of 松竹園. The Tripadvisor point is over 3 km away. The named map feature at the control pin lacks a street number.'),
'sgM68':('w394754','The secondary guide and visitor listing both name 475 Changi Road, over 2 km from the Bib location. No same-site rating identified.')}
notes={
'twM03':'The bilingual map label supports the Shilin name. A similarly named place outside Taipei cannot supply its ratings.',
'twM05':'The mapped rice cake shop is 5 m from the pin. Ratings for a food tour cannot be used for the shop.',
'twM07':'Two guides and the local directory agree on the Datong site. HUGH dessert bar in Shilin is a separate outlet.',
'twM09':'小酌之家 is a close local name and position. The available records lack a usable rating and count.',
'twM10':'The Gongguan name also appears as Xiong Ji. The Tianjin Scallion Pancake candidate on Yanji Street is a different business.',
'twM30':'A local directory confirms the Japanese and English name 2 m from the guide pin. Its entry supplies location only.',
'twM31':'醉楓園小館 is corroborated by a local directory and nearby map feature. Neither supplies a visitor panel.',
'hkM02':'The guide places Art & Taste in the Carfield Commercial Building. TATE Dining Room is a separate business on Lok Ku Road.',
'hkM30':"The Wan Chai entry appears on Thomson Road. Pang’s Kitchen at Yik Yam Street is a different business.",
'hkM42':"The Western District entry on Queen’s Road West is distinct from Sang Kee Restaurant on Lockhart Road.",
'hkM48':'One guide lists two addresses in Tsim Sha Tsui. No individual branch panel was established.',
'hkM57':'The guide lists several outlets. No rating panel was identified for Jordan specifically.',
'hkM60':'The Wan Chai map label and hk-G014.13 agree on 7 Heard Street. One article reports Google 4.1 / 850+ and OpenRice 3.3 / 250+. Both ratings miss the lead floors. The article is a secondary source.',
'sgM01':'Michelin and the map identify stall #01-39 at Amoy Street Food Centre. The centre and the Guoco Tower outlet have different identities.',
'sgM04':'The Shenton Way map point is 35 m away. The strong Google panel at CHIJMES belongs to the Victoria Street outlet and cannot transfer.',
'sgM13':'The guide mentions a Cheok Kee in East Coast Lagoon. The Bib pin is near Geylang Bahru Market & Food Centre.',
'sgM15':'The guide names the stall at Ghim Moh. A suggestion for The Braised House does not establish the same operator.',
'sgM18':'A nearby Google review widget in the Little India guide applies to another venue. No stall panel was established.',
'sgM31':'A map point indicates #01-18 at Amoy Street. Guides mention another unit and a separate Bukit Merah outlet.',
'sgM33':'Michelin and sg-G389.112 agree on Newton stall #01-73. Another guide gives #01-05. No stall-level rating found.',
'sgM41':'Michelin names the Jurong West outlet. The two guide mentions refer to Tiong Bahru.',
'sgM57':'The similarly named M Thai Restaurant & Bar has no verified link to the MP Thai outlet at Vision Exchange.',
'sgM61':'The Michelin page and two guides identify Old Airport Road #01-32. The food centre total cannot establish the stall’s reach.',
'sgM64':'The Michelin page and two guides identify Hong Lim #02-17. The food centre panel cannot establish the stall’s reach.',
'sgM72':'The Michelin page names Whampoa Makan Place. The Punggol Coast guide mention covers a different location.',
'sgM84':'The control is Tiong Bahru Market #02-82. The visitor listing covers 111 Somerset Road.',
'sgM90':'The nearby map entry gives Xiangyee Hunan Cuisine on Killiney Road. A usable visitor panel was absent.'}
for group in (props,likely,unsure):
 for k,(_,reason)in group.items():notes[k]=reason
roles=defaultdict(list)
for group,role in [(props,'Proposed branch match'),(likely,'Likely name only'),(unsure,'Unresolved')]:
 for k,(eid,_)in group.items():roles[k].append((eid,role))
roles['sgM87'].append(('d3649611','Likely name only'))
roles['hkM65'].extend([('t1966886','Unresolved'),('d4228429','Unresolved')])
roles['hkM60'].extend([('G014.13-google','Secondary quote'),('G014.13-openrice','Secondary quote')])
for k,eid in {'hkM31':'w171446','sgM04':'w1253671','sgM84':'w2222077'}.items():
 roles[k].append((eid,'Different outlet'))
for k,eid in {'twM07':'i63529e3a658aba09eeb6fcff','twM30':'i6880e213927f80ba79c48b63','twM31':'i559d20b7c03a103ee86c4273','twM13':'i559d2829c03a103ee86c4718'}.items():
 roles[k].append((eid,'Location only'))
# Retain the original display, including K rounding and plus signs for quoted lower bounds.
def details(k,key):
 if key in S:
  r=S[key]
  return ['Atlas listing',r['Source'],r['Listing name'],r['Listed address'],r['Listed latitude'],r['Listed longitude'],r['Stars'],r['Count'],r['Original display'],'Rounded' if r['Rounded']=='Yes'else'As listed',r['Access date'],r['Rating page'],r['Listing URL'],r['Google place identifier']]
 if key.startswith('hk-G014.13-'):
  m=M['hk-G014.13'];g=regs['hk-G014'];article=js('books/hk/match/pairleads.json')
  phrase='靠得住 地址 香港灣仔克街7號'
  assert any(phrase in z[2]and'Google 4.1分 (850+則)、OpenRice 3.3分 (250+則)'in z[2]for z in article)
  source,r,v=('Google',4.1,850)if key.endswith('-google')else('OpenRice',3.3,250)
  return ['Guide quotation',source+' via '+m['Publisher'],m['Source name'],m['Branch or context'],'','',r,v,str(v)+'+','Lower bound',g['Access date'],m['URL'],'','']
 x=E[key]
 printed=str(x['v'])
 if x['source']=='top':
  o=js(ROOT.parent/x['path'])
  record=next(r for r in o['rows']if str(r['id'])==key[4:])
  assert record['r']==x['r']and record['v']==x['v']and record['placeId']==x['placeid']
  printed=record['printed']
 elif x['source']=='ct':
  o=js(ROOT.parent/x['path'])
  assert any(str(i.get('poiId'))==key[4:]and i.get('commentScore')==x['r']and i.get('commentCount')==x['v']for i in o['rows'])
 if x['source']=='local only':
  local=ROOT/'raw/local'/('place-'+key[4:]+'.json')
  if local.exists():
   item=js(local)
   assert item['name']==x['name']and item['addr']==x['addr']
   x=dict(x,lat=item['geo']['latitude'],lon=item['geo']['longitude'],ref=item['source'],date=item['accessed'][:10])
  return ['Local directory','iFoodie',x['name'],x['addr'],x['lat'],x['lon'],'','','','',x['date'],x['ref']or x['url'],x['url'],'']
 return ['Preserved index','Google via Top-Rated.Online'if x['source']=='top'else'Ctrip',x['name'],x['addr'],x['lat'],x['lon'],x['r'],x['v'],printed,'Rounded' if 'K'in printed else'As listed',x['date'],x['ref'],x['url']if x['url']!=x['ref']else'',x['placeid']]
def joined(items):
 return ' | '.join(items)
thresholds={(r['City'],r['Route']):r for r in load('builds/proofs/Checks/Admission-thresholds.csv')if r['Category']=='Food & Drink'}
def screen(k,values):
 # Conservative test, giving ambiguous records the benefit of the doubt. Other outlets stay excluded.
 pairs=[(float(a[6]),int(a[7]),a[1].split(' via ')[0]) for role,a in values if role not in ('Different outlet','Location only')and a[6]!='']
 if not pairs:return 'No attributable panel'
 cityname=orig[k]['City']
 for route in ('Standard','Wide','Exceptional','Agreement'):
  cut=thresholds[cityname,route]
  lead=[t for t in pairs if t[0]>=float(cut['Lead star minimum']) and t[1]>=int(cut['Count minimum'])]
  if not lead:continue
  if route=='Agreement':
   second={t[2]for t in pairs if t[0]>=float(cut['Two-platform rating minimum'])and t[1]>=int(cut['Count required on each'])}
   if len(second)<2:continue
  raise ValueError(('Potential pass, review before release',k,route,lead))
 return 'Below minimums even if linked'
review=[];pairs=[];contexts=[];remap=[];unresolved=[];additions=[];counts=Counter()
header='Test ID|City|Entry|Original match|Original candidate ID|Original decision|Original selected ID|Recheck|New admission|Evidence ID list|Reason|Panel test|Mention ID list|Michelin ID|Michelin cuisine|Michelin district|Michelin address if captured|Michelin latitude|Michelin longitude|Michelin URL|List page|Access date|Map use|Map name|Map English name|Map address tags|Map latitude|Map longitude|Approximate metres from Michelin|Map URL'
pairheader='Test ID|City|Entry|Evidence ID|Evidence role|Record type|Source|Listing name|Source address|Source latitude|Source longitude|Stars|Count|Displayed count|Precision|Access date|Rating or location page|Listing URL|Google place identifier|Michelin latitude|Michelin longitude|Michelin URL|Map URL|Approximate metres from Michelin to listed point'
for k,b in B.items():
 r=orig[k];c=k[:2];card=mic[b['url']];point=osm(k)
 fields=[k,r['City'],b['name']]
 branch=point[0]
 rows=[];keys=[]
 for eid,role in roles[k]:
  key=c+'-'+eid
  d=details(k,key)
  rows.append((role,d))
  keys.append(key)
  delta=dist(b,(d[4],d[5]))if d[4]and d[5]else''
  pairs.append([*fields,key,role,*d,b['lat'],b['lon'],b['url'],point[-1],delta])
 if r['Match']=='direct':
  status='Original direct'
  reason='Original candidate ID verified in the current pool.'
  assert not rows
 elif k in props:status='Proposed branch match'
 elif k in likely:status='Likely name only'
 elif k in unsure:status='Unresolved panel'
 elif k=='hkM60':status='Secondary quote'
 elif any(role=='Different outlet'for role,_ in rows):status='Different outlet'
 elif k in loclinks or rows or context[k]:status='Location or name only'
 elif b.get('address'):status='Michelin address only'
 elif branch:status='Nearby centre only'
 else:status='No usable panel'
 if r['Match']!='direct':
  if k in notes:reason=notes[k]
  elif status=='Michelin address only':reason='The control includes an address. No branch rating with a review count was found.'
  elif branch=='Nearby centre only':reason='A food centre is mapped near the control. Its ratings cannot establish a stall’s individual performance.'
  elif context[k]or branch:reason='A name or location is available. The preserved records lack an attributable branch rating and count.'
  else:reason='No usable visitor rating and count for this branch in the reviewed records.'
 for mid in context[k]:
  m=M[mid];g=regs[m['Guide ID']]
  purpose=('Other location'if mid in other else'Multiple outlets'if mid in multi else'Conflicting unit'if mid in conflict else'Quoted panels'if mid=='hk-G014.13'else'Name or location lead')
  contexts.append([*fields,mid,purpose,m['Source name'],m['Branch or context'],m['Publisher'],m['URL'],g['Access date']])
 row=[*fields,r['Match'],r['Candidate links'],r['Decision'],r['Directly selected IDs'],status,'No',joined(keys),reason,screen(k,rows)if status!='Original direct'else'Original decision retained',joined(context[k]),card['michelin_id'],b['style'],district[card['michelin_id']],b.get('address',''),b['lat'],b['lon'],b['url'],b['listpage'],b['date'],*point]
 review.append(row);counts[status]+=1
 if k in props:remap.append(row)
 elif r['Match']!='direct':unresolved.append(row)
assert len(remap)==5 and len(unresolved)==115 and len(review)==203
assert len(set(p[3]for p in pairs))==len(pairs)
assert sum(bool(r[6])for r in review)==9
assert sum(p[11]!=''for p in pairs)==22
assert all(k in GEO for k in set(loclinks)|{k for k,v in roles.items()if v}|{k for k,v in context.items()if v})
emit('Bib-review',header,review)
emit('Bib-remaps',header,remap)
emit('Bib-unresolved',header,unresolved)
emit('Bib-pairs',pairheader,pairs)
emit('Bib-context','Test ID|City|Entry|Mention ID|Use|Source name|Branch or context|Publisher|URL|Access date',contexts)
emit('Bib-additions','Test ID|City|Entry|New Atlas ID|Branch|Evidence IDs|Admission route',additions)
print(counts)
# Keep control metadata self-contained if the folder travels separately.
emit('Bib-thresholds','City|Route|Lead star minimum|Count minimum|Combined minimum|Two-platform rating minimum|Count required on each',[[r[n]for n in ('City','Route','Lead star minimum','Count minimum','Combined minimum','Two-platform rating minimum','Count required on each')]for r in thresholds.values()if r['City']in {u['City']for u in orig.values()}])
print(len(P),len(F),len(S),len(M),len(E))
for name in ('README.md','verify.py'):shutil.copyfile(HERE/name,D/name)
files=sorted([*D.glob('*.csv'),D/'README.md',D/'verify.py'])
(D/'checksums.sha256').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.name+'\n'for f in files),encoding='utf-8')
subprocess.run([sys.executable,'-I','-B',str(D/'verify.py')],check=True)
DEST.mkdir(exist_ok=True)
assert {p.name for p in DEST.iterdir()}<={p.name for p in D.iterdir()}
for f in sorted(D.iterdir()):os.replace(f,DEST/f.name)
temp.cleanup()
