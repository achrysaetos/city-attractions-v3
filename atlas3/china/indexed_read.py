from log_discovery import *
from public import *
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser()
 p.add_argument('c');p.add_argument('ids',nargs='+');p.add_argument('-l',type=int,default=850);p.add_argument('-p',type=str);p.add_argument('-n',action='store_true');p.add_argument('-d',type=float,default=0.8)
 a=p.parse_args(); records=dict(metadata(a.c))
 for i,w in enumerate(a.ids):
  us=list(set(u.replace('http://','https://') for u in records if w in u and u.startswith(('http://','https://'))))
  if len(us)!=1:print('choose',w,us[:6]);continue
  u=us[0]
  if a.n: print(u,records.get(u));continue
  print(read(u,a.p,a.l),flush=True)
  if i<len(a.ids)-1:time.sleep(a.d)
