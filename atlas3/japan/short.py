from dossiers import *
def ch(c,m='.',ids=None,g=None,gate=None,mv=0,exc='?',flags=''):
 q=load(c)
 for i,r in q.items():
  if ids and i not in ids.split():continue
  if g and r['g']not in g:continue
  if gate and gate not in r['allowed']:continue
  if r['v']<mv or (exc!='?' and r['state']==exc):continue
  if not re.search(m,' '.join(r['alt']+r['tags'][:1]),re.I):continue
  print(i, r['g']+('+'if r['state']=='Review'else '-'), r['name'][:40],r['area'][:12], ' '.join(f"{o['platform']}{o['r']}/{o['v']}" for o in r['obs']),r['allowed'] if 'b'in flags else '',r['tags'][0][:25]if r['tags']and't'in flags else '',r['key']if 'k'in flags else '',r['addr'][:45]if'a'in flags else '')
if __name__=='__main__':ch(*sys.argv[1:])
