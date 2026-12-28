import csv,json,hashlib
from pathlib import Path
from collections import defaultdict,Counter
from register import fields,band
records={}
seen={}
attempts=list(csv.DictReader(Path('attempts.tsv').open(),delimiter='\t'))
log={r['url']:r['status']for r in attempts}
for c,file in [('sz','new.tsv'),('sh','sh.tsv'),('bj','bj.tsv'),('tw','tw.tsv')]+[(k,k+'.tsv') for k in ('ky','os','ty','hk','sg')]:
 doc=csv.DictReader(Path(file).open(),delimiter='\t')
 assert doc.fieldnames==fields
 rows=list(doc)
 grouped=defaultdict(list)
 for v in rows:
  assert v['url'] not in seen,v['url']
  seen[v['url']]=v['visit']
  grouped[v['visit']].append(v)
  assert v['source_id'] in v['url'] and v['source_id'].isdigit() and int(v['source_id'])>0
  assert v['date']=='2026-12-27' and v['group']=='E'
  assert v['use']in ['program','diagnostic','alternative','corroboration']
  assert bool(v['route'])==(v['use']!='diagnostic')
  assert bool(v['regret_hint'])==(v['use']!='diagnostic')
  assert v['lat'] and v['lon'] and v['pin_id'] and v['addr']
  assert log[v['url']]=='200'
  path=Path(v['snapshot'])
  assert path.stem==hashlib.sha256(v['url'].encode()).hexdigest()[:16]
  page=json.load(path.open())
  assert (page['date'],page['url'])==(v['date'],v['url']) and len(page['sha256'])==64
  s=(page.get('schema')or page.get('structured'))[0]
  assert s['sku']==v['source_id']
  t=s['rating']
  assert str(t['ratingValue'])==v['schema_r'] and str(t['reviewCount'])==v['v'] and int(t['bestRating'])==5
  if v['source']=='GetYourGuide':
   assert abs(float(v['schema_r'])-float(v['r']))<.051
   assert v['display_v']==v['v'] and v['display_r']==v['r']
  else:assert v['r']==v['schema_r'] and int(t['worstRating'])==1
  if c=='tw':assert not v['gcj_hypothesis_distance_m']
  if v['source']=='Klook' and v['display_v'].isdigit() and v['display_v']!=v['v']:
   assert v['use']=='diagnostic' and 'Display differs'in v['pair_check']
  assert not any('\t'in val or '\n'in val for val in v.values())
  assert not any(val.startswith(('=','+','-','@'))for val in v.values())
  for k in ['payoff','access','caveat','comparison','candidate_link','pair_check']:
   assert len(v[k])>=16 and ';'not in v[k],(k,v[k])
  assert v['pin_url'].startswith('https://')
 for k,group in grouped.items():
  assert len(set(v['pin_id']for v in group))==1
  assert len(set(v['use']for v in group))==1
  if group[0]['use']=='diagnostic':
   assert all(not v['q_for_same_activity']for v in group)
  else:
   assert len(set(v['source']for v in group))==len(group)
   route,q=band([{**v,'r':float(v['r']),'schema_r':float(v['schema_r']),'v':int(v['v'])}for v in group],c)
   assert all(v['route']==route and v['q_for_same_activity']==q for v in group),(k,route,q)
 print(c,len(rows),'paired sources,',len(grouped),'visits',dict(Counter(g[0]['use']for g in grouped.values())))
print('Verified',len(seen),'unique source URLs and same-page pairs, all result files agree with the shared schema.')
# Paired directory checks. These corroborate labels and flag stale cards on the same site.
import re
from urllib.parse import urlsplit
source_details={}
for c in 'sz sh bj tw ky os ty hk sg'.split():
 for row in csv.DictReader(open(('new'if c=='sz'else c)+'.tsv'),delimiter='\t'):
  key=c,urlsplit(row['url']).hostname,row['source_id']
  assert key not in source_details
  source_details[key]=row
cards=defaultdict(set)
for c in 'sz sh bj tw ky os ty hk sg'.split():
 for p in (Path('public') if c=='sz' else Path('evidence')/c).glob('*.json'):
  page=json.load(p.open())
  if page.get('category')=='detail':continue
  for section in ['links','target_refs','single_card_notes','cards','related','card_labels']:
   for target,label in page.get(section,{}).items():
    sku=re.search(r'/(?:activity|product)/(\d+)(?:-|$)|-t(\d+)/',target)
    if not sku:continue
    key=c,urlsplit(target).hostname,sku[1] or sku[2]
    if key not in source_details:continue
    match=re.search(r'([1-5][.]\d)\s*(?:/ 5\s*)?[(]([\d,K.]+)[)]',label)
    if not match:continue
    stars=float(match[1]);number=match[2].replace(',','')
    row=source_details[key]
    cards[key].add((stars,number))
    if number.isdigit()and number!=row['v']:
     assert number in row['pair_check'].replace(',',''),(key,number)
    if 'K'in number:
     assert abs(float(number[:-1])*1000-int(row['v']))<=50
    assert abs(stars-float(row['r']))<=0.05001,(key,stars,row['r'])
for key,row in source_details.items():
 if float(row['r'])==5 and row['use']!='diagnostic':
  assert cards[key]=={(5.0,row['v'])}and row['display_v']==row['v'],key
print('Every observed directory conflict on the same item is flagged. Checked',len(cards),'items with directory pairs.')
