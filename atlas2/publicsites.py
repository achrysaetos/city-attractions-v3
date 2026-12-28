from official import *
from assist import append
def review():
 city=None
 for l in Path("checks/potential-sites.txt").read_text().strip().splitlines():
  if not l:continue
  if len(l)==2:
   city=l;continue
  k,link=l.split()
  u=valid('https://'+link)
  if not u:continue
  yield city,k,u
def inspect():
 for c,k,u in review():
  if meta(u).exists():r=load(meta(u))
  elif len(sys.argv)==1:time.sleep(1.4);r=visit(u)
  else:continue
  if '200'==r.get('status'):
   print(c,k,u[8:],(r.get('title') or r.get('head',''))[:38],str(r.get('alerts')or "")[:52],flush=True)
  elif len(sys.argv)==1:print(c,k,'--',r.get('status'),flush=True)
def accept(keys):
 ww=set(keys.split())
 for c,k,u in review():
  if k not in ww or not meta(u).exists():continue
  r=load(meta(u))
  if r.get('status')!='200':continue
  append(c,'urls',[k+'|'+u])
  ww.remove(k)
 if ww:print(ww)
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='+':accept(' '.join(sys.argv[2:]))
 else:inspect()
