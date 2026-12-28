from county_locations import *
def run():
 f=Fetch(4.05)
 pins={l.split('|')[0]:l for l in manual('tw','pin')}
 for p in sorted(Path('raw/planplace').glob('*.json'),key=lambda j:(j.stem in pins,j.stem)):
  old=load(p)
  if old.get('row',{}).get('latitude'):continue
  obj=f.page('raw/locationcheck/'+p.name,old['source'],detail)
  if not obj:continue
  r=obj['row'];q=old['row']
  if q['id']!=r['id'] or q.get('placeId')!=r.get('placeId') or not r.get('latitude'):continue
  if p.stem in pins:
   lat,lon=map(float,pins[p.stem].split('|')[1:3]);dr=distance((lat,lon),(r['latitude'],r['longitude']))
  else:dr=-1
  q.update(latitude=r['latitude'],longitude=r['longitude'])
  dump(p,old)
  print(p.stem,q['name'][:21],round(dr),r['latitude'],r['longitude'],flush=True)
if __name__=='__main__':run()
