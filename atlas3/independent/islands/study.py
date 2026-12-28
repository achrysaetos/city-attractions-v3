import re,json,math,csv
import sys
from collections import Counter,defaultdict
from pathlib import Path
sys.path.append('/workspace/atlas3/common')
from rule import norm,evaluate,tsv
from qc import Q,loc
def write(p,rows): Path(p).write_text(''.join('\t'.join(str(x)for x in row)+'\n'for row in rows))
def brief(a):return f"{a['key']}:{a['r']}/{a['v']}"
def report(c,cs='ASRFE',verbose=1,include=None):
 q=Q(c)
 for i,(k,row)in enumerate(q.notes.items(),1):
  if row[1]not in cs or include and k not in include:continue
  a=q.d[k]
  print(i,' '.join(row[:6]),'-',a['g'],a['band'],a['area'],round(a['q'],3),' '.join(brief(o)for o in a['obs']))
  if verbose:
   print(' ',row[6],row[7])
   print('  ',row[8])
  if verbose>1:
   for o in a['obs']:print('   ',o['name'][:65],str(o.get('addr',''))[:110],str(o.get('website',''))[:44],o.get('status','-'))
   if a['pinnote']:print('   ',a['pinnote'])
def unpicked(c,cs='ASFER',v=0):
 q=Q(c)
 for a in sorted(q.arr,key=lambda x:-x['index']):
  k=a['key']
  if k in q.notes or not a['g'] in cs or a['state']!='Review' or a['v']<v:continue
  print(brief(a),a['g'],a['area'],a['name'][:69],','.join(a['tags'])[:40])
if __name__=='__main__':exec(sys.argv[1])
