from inspectjp import *
LISTS=[p for p in Path('.').glob('*.urls')]
def linksheet(name):
 return {i+1:u for i,u in enumerate(Path(name+'.urls').read_text().splitlines()) if u and paths(u)[1].exists()}
def quick(name,expr=None,count=1,window=95):
 for i,u in linksheet(name).items():
  body=txpage(u)
  if expr:
   out=excerpts(u,expr,count,20,window)
   if out:print(i,u.split('/')[2],*out)
  else:print(i,u.split('/')[2],body[:window])
def see(name,ids,r=None,n=2,sz=220,href=False):
 data=linksheet(name)
 for i in map(int,ids.split()):
  if i not in data:print(i,'missing');continue
  u=data[i];t=txpage(u)
  if href:print(i,*xlist(u,r or '.',n))
  elif r:print(i,*excerpts(u,r,n,22,sz))
  else:print(i,t[:sz])
if __name__=='__main__':
 import sys
 q=sys.argv[1:];quick(*q)
