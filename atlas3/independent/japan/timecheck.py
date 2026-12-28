from pathlib import Path
import json,re,collections,sys
root=Path('../..')
x=json.loads(Path('time.snapshot').read_text())
ex={r.split('\t')[0]for r in (root/'staging/ty.access.tsv').read_text().splitlines()}
proof=collections.defaultdict(list)
for f in [root/'blind/ty/team/ty.discovery.tsv',Path('ty.discovery.tsv')]:
 for row in f.read_text().splitlines():
  if not row.strip(): continue
  cat,n,url,date,why,ids=row.split('\t')
  for id in ids.split():
   if (url,why)not in proof[id]:proof[id].append((url,why))
pat=re.compile(r'202[6-9]|January|February|March|April|May |June|July|August|September|October|November|December|New Year|reopen|holiday break|year-end|maintenance|works|renovation|closure|stoppage|repair|\buntil\b|through \d',re.I)
if __name__=='__main__':
 for i,r in enumerate(x):
  k=r['key']
  if k in ex: continue
  test=pat.search(r['note']+' '+r['why']) or any(pat.search(note) for _,note in proof[k])
  if not test and 'all' not in sys.argv: continue
  if sys.argv[1]=='list':print(i,k,r['group'],r['name'][:24],r['note'])
  if sys.argv[1]=='proof' and int(sys.argv[2])<=i<=int(sys.argv[3]):
   print(i,k,r['name'],'|',r['note'])
   if pat.search(r['why']):print('WHY',r['why'])
   print('  -',r['site'])
   for c,(url,why) in enumerate(proof[k]): print(' ',c,'='if url==r['site']else url,'-',why)
