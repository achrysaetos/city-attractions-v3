"""Read the same public detail labels for newly considered places. Existing observations are retained."""
from reliability import *
from qc import rows
import sys
def check(args,audit):
 client=Client(9.5)
 bad={q[-1]for q in rows('log/unavailable.tsv')}
 seen=set()
 for cs in args:
  c,_,opt=cs.partition(':')
  a=Q(c)
  for k in (opt.split(',')if opt else a.notes.keys()):
   if k not in a.d:continue
   for z in a.d[k]['obs']:
    if not requires(z,a.d[k]) or not individual(z) or z['key']in seen:continue
    seen.add(z['key'])
    path=root/f"raw/verify/{c}-{z['key']}-check.json"
    if path.is_file():continue
    if z['url']in bad:print('Unavailable',c,k,z['key']);continue
    print(c,k,z['key'],z['v'],z['r'],a.d[k]['name'][:40],flush=True)
    if audit and not client.blocks:
     note=client.get(z['url'],path,inspect)
     rec=note.get('card',{})
     print('=>',rec.get('numRatings',rec.get('v')),rec.get('rating',rec.get('r')),note.get('flags'),flush=True)
if __name__=='__main__':check([s for s in sys.argv[1:]if not s.startswith('--')],'--fetch'in sys.argv)

