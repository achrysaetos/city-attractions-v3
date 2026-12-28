from world import *
towns={'chiayi':539,'magong':626,'yilan-city':767,'nantou-city':1035,'pingtung-city':2039,'miaoli-city':2471,'yilan-county':4663}
def planner(t):
 links=[a for a in dict.fromkeys(t.xpath('//a/@href')) if "/list/geoCategory/" in a and 'attractions-in-' in a]
 return dict(lists=links[:5])
def visit(towns):
 f=Fetch(3.1)
 for name,idx in towns.items():
  code='tw-'+name
  obj=f.page('raw/planner/'+code+'.json','https://wanderlog.com/tp/'+str(idx)+'/'+name+'-trip-planner',planner)
  for home in obj.get('lists',[])[:1]:wl_collect(code,home,8,f)
if __name__=='__main__':visit(towns)
