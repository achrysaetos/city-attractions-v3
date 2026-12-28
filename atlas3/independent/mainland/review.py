from selected import *
def review(c,*nums):
 d,k,id,dis,f,r,e,l=stage(c)
 for j in nums:
  i=int(j);v=d[i];x=v['key'];print(j,x,v['native'] or v['name'],v['addr'][:38],v['area'],v['lat'],v['lon'],v['g'],v['allowed'],[(a['platform'],a['r'],a['v'])for a in v['obs']]); print(r.get(x,' '),'/'.join(sum([a.get('foods',[])[:4]for a in v['obs']],[]))[:60] )
  for a in v['obs']:
   if a.get('status','') and a['platform']=='c' and v['g']!='F':print(' ',a['status'][:130])
  for g,name,url,date,y,ids in dis:
   if x in ids.split():print(' ',y[:182])
if __name__=='__main__':review(*sys.argv[1:])
