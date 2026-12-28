"""Late challenge logs for each guide selection. Alternatives are prompts only."""
from challenge import Finder,loadp
from qc import *
def test(c,kind='R',n=3):
 items=rx('checks/'+c+'.'+kind+'.check.json')
 look=Finder(c,loadp(c,'candidate' if (ROOT/f'candidate/{c}.json').is_file()else'checks/preview'))
 for x in items:
  y=look.related(x,n)
  print(x['code'],x['name'][:27],'→',' / '.join(f"{z['key']} {z['name'][:24]}"for score,sim,dist,z in y if score>=62))
def tables(c,kind='R',pairs='',notes=''):
 source=rx('checks/'+c+'.'+kind+'.check.json')
 pairs=pairs.split()
 assert len(pairs)==len(source),(len(pairs),len(source))
 path='calibration/'+{'R':'retail','E':'programs'}[kind]+'-map.tsv'
 d={r[0]:r for r in rows(path)};reason={}
 for l in notes.strip().splitlines():
  if not l.strip():continue
  n,s=l.strip().split(' ',1);reason[int(n)]=s
 for i,(t,pair)in enumerate(zip(source,pairs),1):
  k=t['code']; mode={'-':'gap','~':'related','?':'possible','/':'outside','*':'scope','+':'broad'}.get(pair[0],'direct')
  ids=pair if mode=='direct'else pair[1:]
  if not ids:ids='-'
  ids=ids.replace(',',' ')
  if mode!='direct'and mode!='gap':assert reason.get(i),t['name']
  d[k]=[k,mode,ids,reason.get(i,'-')]
  print(k,t['name'][:22],mode,ids)
 save(path,[d[k]for k in sorted(d)])
if __name__=='__main__':
 for c in sys.argv[2:]:test(c,sys.argv[1],2)
