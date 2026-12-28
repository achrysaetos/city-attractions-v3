"""Record the exact working edition for each comparison before matching a single guide."""
from pathlib import Path
import hashlib,json,datetime,sys,shutil
p=Path(__file__).resolve().parent
for c in sys.argv[1:]:
 out=p/c/'ledger'
 if (out/'baseline.sha256').exists():raise ValueError('Already snapshotted '+c)
 rows=[]
 for src,file in [('final/'+c+'.json','baseline-v3.json'),('candidate/'+c+'.json','pool-v3.json'),('candidate/'+c+'.out.json','out-v3.json')]:
  shutil.copy(p.parent/src,out/file)
  rows.append(hashlib.sha256((out/file).read_bytes()).hexdigest()+'  ledger/'+file)
 (out/'baseline.sha256').write_text('\n'.join(rows)+'\n')
 (out/'started.txt').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')+'\n')
 print(c,len(json.loads((out/'baseline-v3.json').read_text())['rows']))

