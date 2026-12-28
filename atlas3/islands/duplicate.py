from places import *
def pairs(c,ty):
 dd=load(c);seenpairs=set()
 isreview=lambda d:d['state']=='Review'
 bound=int(os.getenv('M','25'))
 for d in sorted(dd,key=lambda d:(d['g'],d['area'])):
  if (not os.getenv('ALL') and not isreview(d))or d['g']not in ty or not d['lat']:continue
  k=d['key'];near=[]
  for y in dd:
   if d is y or not y['lat'] or (y['key'],k) in seenpairs:continue
   dist=((111111*(d['lat']-y['lat']))**2+(103000*(d['lon']-y['lon']))**2)**.5
   if dist>bound:continue
   if os.getenv('NOTFOOD') and y['g']=='F':continue
   if os.getenv('SAME') and y['g']!=d['g']:continue
   seenpairs.add((k,y['key']));near.append((dist,y))
  if near:print(k,d['name'][:18],':',' '.join(str(int(q))+'-'+y['key']+' '+y['name'][:22] for q,y in sorted(near,key=lambda x:x[0])))
if __name__=='__main__':pairs(*sys.argv[1:])
