from sh_pair import *
import decide
from datetime import datetime,timezone
def pending():
  rd=Path('desk/fstats-sh.json')
  sd=Path('desk/detail-sh.json')
  rs=json.loads(rd.read_text());ss=json.loads(sd.read_text())
  req=[]
  for z in decide.names('sh','SFEA',partial=False):
   if z['key'] in decide.keys('sh','reject'): continue
   for op in z['obs']:
    if op['platform']!='c': continue
    if op['kind']=='r' and op['key'] not in rs:
      rank=1 if any(v in z['native'] for v in ['菜','面','汤包','老','梅龙镇','小吃','屋','广','海派','酒馆','家','銮','上海','菜馆','排骨','口味','淮海','蟹','祥','大壶春','楼','肴','宋','酒吧','大酒店','点心','菜馆','咖啡']) else 3
      req.append((rank,rd,rs,op))
    if op['kind']=='s' and op['key'] not in ss:
      req.append((0 if z['key'] not in decide.keys('sh','picks') else 2,sd,ss,op))
  req.sort(key=lambda q:q[0]);return req

def sweep():
 errs=0
 for i,(n,fn,saved,op) in enumerate(pending()):
  now = datetime.now(timezone.utc)
  if not '2026-12-27 02:07:00' <= str(now) < '2026-12-27 02:20:28':print('Ended',now,flush=True);break
  k=op['key']
  try:
   out=numbers('sh',op) if op['kind']=='r' else sdetail(op,'sh')
   print(i,k,out.get('native'),out.get('r'),out.get('v'),out.get('stats',{}).get('totalCount'),out.get('error'),flush=True)
   if out.get('error') in (403,429): break
   if out.get('error')==503: errs+=1
   else: errs=0
   if not out.get('error'):
     saved[k]=out;fn.write_text(json.dumps(saved,ensure_ascii=False))
  except Exception as e:
   print(i,k,repr(e),flush=True);errs+=1
  if errs>=3:break
  time.sleep(2.25)
if __name__=='__main__':
 if 'run' in sys.argv:sweep()
 else:print(len(pending()),[(z[-1]['key'],z[-1]['name']) for z in pending()[:10]],datetime.now(timezone.utc))
