from v2 import *
from official import valid,meta,visit
import time
def tocheck(c):
 seen=set()
 for tag in ('main','more'):
  for a in load('checks/'+c+'.'+tag+'.json'):
   v=valid(a.get('website'))
   if v and v not in seen:
    yield a['key'],v,a
    seen.add(v)
def reports(c,save=True):
 known=set(' '.join(manual(c,'sites')).split())
 result=[];no=[];alerts=[];stats=Counter()
 for k,v,a in tocheck(c):
  if not meta(v).exists():stats['pending']+=1;continue
  r=load(meta(v));stats[r['status']]+=1
  title=r.get('title')or''
  line=' | '.join([k,a['name'][:36],title[:70],v,', '.join(r.get('alerts')or[])])
  if k not in known and r.get('status')=='200' and title and not re.search(r'(security check|blocked|verif(?:ication|y)|checking|forbidden|robot|captcha|not found|404|50\d |fatal|suspend|denied|domain for sale|parking|interruption|access restriction|no website|system error|coming soon|just a moment|request rejected|site unavailable|attention required|cloudflare)',title,re.I):
   result.append(line)
  if r.get('alerts'):alerts.append(line)
  if r['status']in('404','410'):no.append(line)
 if save:
  for tag,vals in [('sites',result),('alerts',alerts),('404',no)]:
   Path('checks/'+c+'.'+tag+'.txt').write_text('\n'.join(vals)+('\n' if vals else ''))
 print(c,'for review',len(result),'alerts',len(alerts),'missing',len(no),stats,flush=True)
def run(codes):
 pending={}
 for c in codes:
  for k,u,x in tocheck(c):
   if meta(u).exists() or u in pending:continue
   pending[u]=(c,k,x)
 print(len(pending),'sites pending',flush=True)
 wait={}
 for i,(u,(c,k,a)) in enumerate(pending.items(),1):
  host=urlsplit(u).hostname
  time.sleep(max(1.5,wait.get(host,0)+13-time.time()))
  r=visit(u);wait[host]=time.time()
  if i%25==0 or r.get('alerts'):print(i,c,k,r.get('status'),r.get('alerts',''),flush=True)
if __name__=='__main__':
 allcities=sys.argv[2:] or list(CITIES)
 for c in allcities:reports(c)
 if 'go' in sys.argv:
  run(allcities)
  for c in allcities:reports(c)
