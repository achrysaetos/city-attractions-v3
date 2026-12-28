from twregion import *
from rank import *
def facts(t):
 d=wander(t)['geoTripPlannerPage']['data'];geo=d['geo']
 links={u.split('/')[3]:u for u in t.xpath('//a[starts-with(@href,"/place/details/")]/@href')}
 rows=[]
 for a in d.get('places',[]):
  if not a.get('id') or not a.get('numRatings'):continue
  r=select(a,'id name placeId categories address rating numRatings tripadvisorLocationId tripadvisorRating tripadvisorNumRatings website permanentlyClosed businessStatus')
  r['path']=links.get(str(a['id']))
  r['geokeys']=list((a.get('geo')or{}).keys())
  rows.append(r)
 return dict(geo=geo['name'],country=geo.get('countryName'),rows=rows)
def fresh():
 known={a['key']:a for a in all_rows('tw').values()}
 out={}
 for p in Path('raw/planex').glob('*.json'):
  a=load(p)
  if a.get('country') and a.get('country')!='Taiwan':print('CHECK',a['geo'],a['country']);continue
  for b in a.get('rows',[]):
   if not b.get('rating') or not b.get('numRatings'):continue
   k='w'+str(b['id'])
   if k in known or b.get('permanentlyClosed') or 'CLOSED' in (b.get('businessStatus') or ''):continue
   z={'r':b['rating'],'v':b['numRatings']}
   if qualifies(z,'tw'):out[k]=(a['source'],b)
 return dict(sorted(out.items(),key=lambda x:-score(x[1][1]['rating'],x[1][1]['numRatings'],.2)))
def run():
 Path('raw/planex').mkdir(exist_ok=True)
 f=Fetch(3.1)
 for name,i in {**regions,**towns,'yilan-county':4663,'chiayi':539}.items():
  x=f.page('raw/planex/'+name+'.json','https://wanderlog.com/tp/'+str(i)+'/'+name+'-trip-planner',facts)
  if x:print(name,len(x['rows']),len([z for z in x['rows'] if z['path']]),x.get('country'),flush=True)
if __name__=='__main__':
 if len(sys.argv)==1:run()
 for k,(_,b) in fresh().items():print(k,b['name'][:38],b['rating'],b['numRatings'])

