from twregion import *
def info(t):
 d=wander(t)['geoTripPlannerPage']['data']
 home=d['geo'];rel=d['relatedPagesData']
 return dict(zone=home.get('name'),place=list((d.get('places')or[{}])[0]),nearby=[list((rel.get(k)or[{}])[0]) for k in ['nearbyAttractions','nearbyRestaurants']],hints=list(home)[:22],n=len(d['places']))
if __name__=='__main__':
 f=Fetch(3.1)
 for i,k in [(2471,'miaoli-city'),(86668,'taiwan')]:
  x=f.page('raw/planner/'+k+'-struct.json','https://wanderlog.com/tp/'+str(i)+'/'+k+'-trip-planner',info)
  print(k,x,flush=True)

