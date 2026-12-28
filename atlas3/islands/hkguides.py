from intelligence import *
from review import coverage
from places import qnames
def articles():
 rs=rows('hk.links');x={k:u for k,u in rs}
 guides=[];seen=set();i=0
 for district in 'cw ea so wc kc kt ssp wts ytm is ki no sk st tp tw tm yl'.split():
  u='https://www.gohk.gov.hk/en/districts/'+district+'.php'
  k='go'+district
  if k not in x:rs.append([k,u])
  names=links(u)
  for name,v in names:
   if 'spot_detail.php?spot='not in v or v in seen:continue
   seen.add(v);i+=1;k='G'+str(i)
   if k not in x:rs.append([k,v])
   guides.append([k,name,district,v])
 for i,(name,v,b,src) in enumerate(rows('hk.travel.tsv'),1):
  k='H'+str(i);p='P'+str(i)
  if k not in x:rs.append([k,v])
  if p not in x:rs.append([p,src])
  guides.append([k,name,src.split('/')[-1][:-5],v])
 for i,u in enumerate(sorted(set(u for gs in pathlib.Path('.').glob('guides*.txt')for u in gs.read_text().splitlines()if 'hongkong' in u or '.hk/'in u or 'hong-kong' in u)),1):
  k='HK'+str(i)
  if k not in x:rs.append([k,u])
 savetab('hk.guides.tsv',guides);savetab('hk.links',rs);print(Counter(k[0] for k,*r in guides))
def search(pattern='.',origin='HG'):
 for k,n,d,v in rows('hk.guides.tsv'):
  if k[0]in origin and re.search(pattern,n,re.I):print(k,n[:51])
def ask(out,items):
 d=docmap('hk');queue=[]
 for o in items:
  if not o.startswith(('G','H')):continue
  u=d[o]
  if not fetch(u)[0].get('code'):queue.append(u)
 write_urls(out,queue)
def baseheads():
 d=docmap('hk')
 for k,v in rows('hk.links'):
  if not re.fullmatch('HK[0-9]+',k):continue
  m,b=fetch(v)
  if m.get('code')==200 and not('/neighbourhoods/'in v or '/districts/' in v):print(k,v[:80])
if __name__=='__main__':
 cmd,*a=sys.argv[1:]
 if cmd=='articles':articles()
 if cmd=='s':search(*a)
 if cmd=='ask':ask(a[0],a[1:])
 if cmd=='base':baseheads()
