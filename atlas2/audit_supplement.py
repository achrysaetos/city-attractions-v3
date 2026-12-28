"""Assemble the field notes referred to in the interactive audit."""
import csv, json, re, io
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit
from review2 import parse_cases
codes='sh ty ky os sz bj tw hk sg'.split()
lookup={c:json.loads(Path('release/'+c+'.dossier.json').read_text())for c in codes}
def save(file,cols,records):
 out=Path('kit2/Evidence')/file
 with out.open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f,quoting=csv.QUOTE_ALL)
  w.writerow(cols)
  for r in records:
   assert len(r)==len(cols)
   assert not any(re.match(r'^\s*[+=@-]',str(v))for v in r)
   assert not any('\n'in str(v)for v in r)
   w.writerow(r)
 print(out,len(records),flush=True)
def context_files():
 from local_context import table
 saved=table()
 save('Japan dining.csv',['Atlas ID','Destination','Rank','Name','Sample','Lead platform','Largest listing stars','Largest count','Rounded lead count','Lead source','Tabelog name','Tabelog address','Tabelog score','Reviewers shown','Tabelog listing','Branch note','Checked','Scoring method'],saved)
 place_index={};allids={}
 for c in codes:
  for row in lookup[c]['places']+lookup[c]['excluded']:
   allids.setdefault(row['k'],[]).append(c)
   place_index[(c,row['k'])]=row
 def identity(c,k):
  row=place_index[c,k]
  return [c+'-'+k,lookup[c]['meta']['city'],row['n'],row['s'],row.get('rank')or'']
 addr=[]
 for line in Path('agents/japan/other/cn/geo-links.txt').read_text().splitlines():
  if not line or line.startswith('#'):continue
  c,k,u,why=line.split('|',3)
  assert u.startswith('https://www.openstreetmap.org/')
  if k=='c10775835':why='The named Zengguang Road noodle restaurant at no. 11 supplies the published pin.'
  elif k=='c90784':why='The outline identifies the Wild Duck Lake Wetland Park itself.'
  elif k=='c76783':why='The Shanghai Film Park boundary contains the pin. The west gate lies farther west.'
  elif k=='c11318990':why='A restaurant with the same Chinese name sits 14 m from the pin on Fenghuang Road. The street number is unconfirmed.'
  addr.append(identity(c,k)+[u,why])
 save('Additional pin checks.csv',['Record ID','Destination','Name','Decision','Published rank','OSM page','Cross-check'],addr)
 checks=[]
 path=Path('agents/china/other/reopening/public-proof.tsv')
 for r in list(csv.reader(path.open(encoding='utf-8-sig',newline=''),delimiter='\t'))[1:]:
  if not r:continue
  key,u,quote,summary=r
  assert len(allids[key])==1 or key in ['w393893']
  c='sz'if key=='w393893'else allids[key][0]
  if key=='w79430':summary='The outdoor exhibition ended on 31 August 2026. The indoor shop has a distinct review history.'
  if key=='w126900':summary='Honda plans to open a new Welcome Plaza Hub at 1-12-32 Minami-Aoyama on 23 January 2027. Reviews belonged to the earlier address.'
  if key=='w79250':summary=summary.replace(' Do not transfer ratings.','')
  if key in ('w5659968','w393893'):summary='The address belongs to Hong Kong, outside the Shenzhen area.'
  assert u.startswith('https://')
  checks.append(identity(c,key)+[summary,u])
 checks.append(identity('sg','w398876')+['Development work closes Bay East Garden. The promenade and part of the area under the bridge remain accessible.','https://www.gardensbythebay.com.sg/en/things-to-do/attractions/bay-east-garden.html'])
 save('Access checks.csv',['Record ID','Destination','Name','Decision','Published rank','Finding on 26 December 2026','Source'],checks)
 from closure_supp import supplement
 supplement(save,checks,lookup)
def run():
 context_files()
 from volumecheck import supplement
 supplement(save)
 dests={c:lookup[c]['meta']['city'] for c in codes}
 cases=parse_cases()
 result=[]
 for c in codes:
  a=lookup[c]
  xs={v['k']:v for v in a['places']}
  more={v['k']:v for v in a['excluded']+a['old']}
  for id,status,title,reason,*refs in cases[c]:
   it=(more if status=='X' else xs)[id]
   links=[val for ix in range(0,len(refs),2)for val in (refs[ix+1],refs[ix])]
   result.append([dests[c],c+'-'+id,it['n'],it['s'],it.get('rank') or '',title,reason,*links,*(['']*(4-len(links)))])
 save('Decision examples.csv',['Destination','Record ID','Name','Decision','Rank','Issue','Explanation','Supplement 1','Link 1','Supplement 2','Link 2'],result)
 a=lookup['hk']
 rows=[]
 places={p['key']:p for p in json.loads(Path('release/hk_final.json').read_text())}
 inpath=Path('agents/china/other/extra/licence_check.csv')
 for r in csv.DictReader(inpath.open(encoding='utf-8-sig',newline='')):
  p=places[r['key']]
  assert r['venue']==p['name']
  assert urlsplit(r['public source']).scheme=='https'
  rows.append(['hk-'+p['key'],p['rank'],p['name'],p['native'],r['match'],r['licence'],r['registered name'],r['registered address'],r['observed'],r['public source']])
 rows.sort(key=lambda r:r[1])
 assert len({r[0] for r in rows})==len(rows)
 save('Hong Kong premises.csv',['Atlas ID','Rank','Name','Local name','Scope of match','Licence','Registered name','Registered address','Checked','Public source'],rows)
 print(Counter(r[4]for r in rows))
 corrections=[]
 for c in codes:
  f=Path('edits/'+c+'.reopened')
  if not f.exists():continue
  names={x['k']:x for x in lookup[c]['places']}
  for text in f.read_text().splitlines():
   k,link,follow,why=text.split('|')
   row=names[k]
   assert link.startswith('https://')and follow.startswith('https://')
   corrections.append([c+'-'+k,dests[c],row['n'],row['s'],row['rank']or'',why,link,follow])
 save('Reopenings.csv',['Candidate ID','Destination','Name','Decision','Rank','Reason for fresh review','Operator reference','Follow-up information'],corrections)
if __name__=='__main__':run()
