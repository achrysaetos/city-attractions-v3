from govguide import *
def pages():
 for k in ['sze:14:2','sze:14:3','sze:14:4','sze:15:2','sze:15:3','sze:15:4','sze:15:5','sze:15:6','sze:18','sze:36']:
  yield k
  ob=loadurl(argurl(k))
  for i,(l,u)in enumerate(ob['links']):
   if match(u,r'node_\d+_\d+.htm'):yield k+':'+str(i)
def loadmatches(fn):
 for r in Path('checks/'+fn+'.txt').read_text().strip().splitlines():
  if r.startswith('#')or not r.strip():continue
  c,k,idx=r.split()[:3]
  yield c,k,idx
def verify(fn,apply=False):
 seen=set()
 for c,k,idx in loadmatches(fn):
  a=loadurl(argurl(idx))
  where=Path('edits/'+c+'.urls');known=where.read_text() if where.exists()else''
  assert not (c,k)in seen,(c,k)
  seen.add((c,k))
  if not a or not a.get('title')or a.get('status')!=200:print('skip',c,k,idx);continue
  print(c,k,idx,a['title'][:52])
  if apply and k+'|'not in known:
   with where.open('a') as f:f.write(k+'|'+a['dest']+'\n')
def catalogue():
 for k in pages():
  a=loadurl(argurl(k))
  if not a:continue
  for i,(lab,u)in enumerate(a['links']):
   if 'content_' in u and lab:print(k+':'+str(i),lab[:46])
if __name__=='__main__':
 if sys.argv[1]=='read':grab(pages())
 elif sys.argv[1]=='list':catalogue()
 elif sys.argv[1]=='+':grab([i for c,k,i in loadmatches(sys.argv[2])])
 else:verify(sys.argv[2],sys.argv[1]=='approve')
