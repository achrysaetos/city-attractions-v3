from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.rule import *
def work(c,pat,path):
 r=rx(pat)
 for x in sorted(read(root/f'{path}/{c}.json'),key=lambda a:-a['v']):
  if not any(r.search(s)for s in x['alt']+[x['key']]):continue
  print(x['key'],x['g']+('+'if x['state']=='Review'else'-'),x['name'][:45],str(x['r'])+'/'+str(x['v']),(' '.join(y['name'][:20] for y in x['obs'][1:]))[:30])
if __name__=='__main__':
 for pair in sys.argv[1:]:
  c,pat=pair.split('=',1);work(c,pat,'checks/preview')
