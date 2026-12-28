from moreworld import *
regions={'taiwan':86668,'nantou':87076,'yunlin':87246,'pingtung':87374,'miaoli':87493,'hsinchu-county':87581,'taitung':86902,'hualien':86899,'penghu':86961,'yilan':86996,'changhua':86911,'douliu':1594,'zhubei':2779,'ruifang':146241,'banqiao':146240,'toufen':5499}
def pars(t):
 p=[v for v in dict.fromkeys(t.xpath('//a/@href')) if '/list/geoCategory/' in v]
 dx=wander(t)
 props={k:len(str(v)) for k,v in dx.items() if len(str(v))>6000}
 main=next((k for k in ('geoPage','tripPlannerPage','destinationPage') if k in dx and k in props),None)
 return dict(lists=p,props=props,main=main,structure=list(dx[main].keys()) if main else [])
def process():
 f=Fetch(3.2)
 for q,id in regions.items():
  code='tw-'+q
  z=f.page('raw/planner/'+code+'.json','https://wanderlog.com/tp/'+str(id)+'/'+q+'-trip-planner',pars)
  if not z:continue
  lists=z.get('lists',[])
  home=next((x for x in lists if 'top-things-to-do-' in x),None)
  if not home:home=next((x for x in lists if 'attractions' in x),None)
  print(q,len(lists),home or lists[:1],flush=True)
  if home:wl_collect(code,home,50 if q=='taiwan' else 21 if q in ('yilan','nantou','pingtung','miaoli','yunlin') else 14,f)
if __name__=='__main__':process()
