from twregion import *
def skeleton(v,n):
 if isinstance(v,dict) and n:
  return {k:skeleton(w,n-1) for k,w in v.items() if n==3 or len(str(w))>115}
 if isinstance(v,list) and v and n:
  return [len(v),skeleton(v[0],n-1)]
 return type(v).__name__
def check_schema(t):
 d=wander(t)['geoTripPlannerPage']
 return dict(geo=skeleton(d,3))
def run():
 f=Fetch(3.2)
 f.page('raw/planner/tw-see.json','https://wanderlog.com/tp/2471/miaoli-city-trip-planner',check_schema)
 for n in ['yunlin','miaoli','nantou','pingtung','hsinchu-county','taitung','changhua','hualien','yilan','penghu','douliu','toufen','banqiao','zhubei','ruifang']:
  code='tw-'+n
  p=Path('raw/planner/'+code+'.json')
  if not p.exists():continue
  z=load(p)
  if not z.get('lists'):continue
  home=next((l for l in z['lists'] if 'top-things-to-do' in l),None) or z['lists'][0]
  wl_collect(code,home,11,f)
 for c in ('nt','tc','tn','ks','to','hc','hl','tt','ch','kl','tw'):
  wl_collect(c,anchor(c),98 if c=='tw' else 56 if c in ('nt','tc','tn','ks') else 37,f)
if __name__=='__main__':run()
