from v2 import *
from official import valid,meta,visit
import time
def include(c):
 allowed=set(' '.join(manual(c,'sites')).split())
 ap=Path('release/'+c+'.sites')
 if ap.exists():allowed.update(ap.read_text().split())
 override={l.split('|')[0]:l.split('|')[1] for l in manual(c,'urls')}
 op=Path('release/'+c+'.urls')
 if op.exists():override.update({l.split('|')[0]:l.split('|')[1] for l in op.read_text().splitlines() if l and not l.startswith('#')})
 names=get_guide(c)
 for a in load('checks/'+c+'.main.json'):
  k=a['key']
  if k not in visitor(c) and not (c=='ty' and k in names and len(visitor(c))<12):continue
  u=valid(override.get(k)or a.get('website'))
  if not u:continue
  yield k,u,names.get(k,['',a['name']])[1],('MAN'if k in override else 'OLD' if k in allowed else 'NEW')
def audit(codes):
 out={tag:[] for tag in ('NEW','OLD','MAN','failed','alerts')}
 for c in codes:
  a=Counter()
  for k,u,n,typ in include(c):
   r=load(meta(u))if meta(u).exists()else{}
   good=bool(r.get('status')=='200' and r.get('title'))
   title=r.get('title') or r.get('status')or'pending'
   a[typ if good else 'failed']+=1
   text=f"{c} {k} {n[:37]} | {title[:58]} | {u}"
   if r.get('final')and urlsplit(u).netloc!=urlsplit(r['final']).netloc:text+=' -> '+r['final']
   out[typ if good else 'failed'].append(text if good else typ+' '+text)
   if r.get('alerts'):out['alerts'].append(text+' '+str(r['alerts']))
  print(c,a,flush=True)
 for t,s in out.items():
  Path('checks/finalsite.'+t).write_text('\n'.join(s)+'\n')
def run(codes):
 todo={}
 for c in codes:
  for k,u,n,flag in include(c):
   if meta(u).exists()and load(meta(u)).get('status')not in ('gaierror','ConnectTimeout','ReadTimeout'):continue
   todo[u]=(c,k)
 print('pending',len(todo),flush=True)
 last={}
 for i,(u,(c,k))in enumerate(todo.items()):
  host=urlsplit(u).hostname
  time.sleep(max(1.3,last.get(host,0)+11-time.time()))
  r=visit(u);last[host]=time.time()
  print(i,c,k,r.get('status'),host,r.get('alerts',''),flush=True)
if __name__=='__main__':
 codes=sys.argv[2:]or list(CITIES)
 if 'go'in sys.argv:run(codes)
 audit(codes)
