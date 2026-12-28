from explorer import *
from details import *
from top import main as cityurls
from pathlib import Path
def indices():
 for slug,targets in [
 ('cooking_class','tw ty ky os hk sg'),('pottery_classes','ky os tw ty'),('jazz_club','ty ky os hk sg tw'),('dinner_theater','os ty ky hk sg'),('performing_arts_theater','ty'),('traditional_teahouse','ky ty tw hk'),('chinese_tea_house','tw hk sg'),('boat_tour_agency','os sg hk ty ky'),('handicraft_museum','ky ty tw'),('art_center','tw ky hk os ty sg'),('cultural_center','tw hk sg ky ty os'),('craft_store','ky os'),('tea_house','tw hk ky'),('tour_operator','tw ky os sg hk'),('traditional_restaurant','tw hk'),('outdoor_activity_organizer','hk sg tw'),('national_museum','ty ky'),('heritage_museum','tw hk sg'),('theme_park','ty os sg hk'),('amusement_center','ty'),('historical_landmark','ty'),('night_market','hk sg tw')]:
  for c in targets.split():
   for p in sorted(list(L.glob(c+'.*.json'))+list(L.glob(c+'.json'))+list(D.glob(c+'_*.json'))):
    if not (p.stem.startswith(c+'_')or p.stem.startswith(c+'.')or p.stem==c):continue
    info=read(p)
    u=next((urljoin(base,q) for n,q in info.get('links',[]) if q.split('?')[0].endswith('/@'+slug)and cityurls[c]+'/'in q),None)
    if not u:continue
    key=c+'_'+slug
    if not (D/(key+'.json')).exists()and not(D/(key+'_local.json')).exists():yield key,u
    break
def pull():
 f=Client(6)
 ct=0
 for key,u in list(indices()):
  info=f.get(u,D/(key+'.json'),examine)
  print(key,len(info.get('rows',[])),flush=True)
  if f.blocks:return
  if info.get('rows'):ct=0
  else:ct+=1
  if ct>=7:print('Seven empty groups, pause.');return
def extend():
 jobs=read('checks/jobs.json')
 arr=[];seen=set(t['id']for t in jobs)
 for c in names:
  base=read('archive/'+c+'.json')['records']
  keys={x['key']for x in base};pids={x['placeid']for x in base if x.get('placeid')}
  for p in sorted(D.glob(c+'_*.json')):
   q=read(p)
   if not q.get('rows'):continue
   for t in q['rows']:
    if t['id'] in seen or not t['v']or t['v']<100 or not t['r']or t['r']<4.1 or t.get('placeId')in pids or 'd'+str(t['id'])in keys:continue
    if not re.search('dinner_theater|pottery|cooking|tea_house|teahouse|jazz_club|tour_operator|culture|cultural_center|special|heritage_museum|art_center|boat_tour_agency|craft_store|outdoor_activity_organizer|night_market|traditional_restaurant|handicraft|theme_park|national_museum',p.stem):continue
    seen.add(t['id'])
    a=dict(t,key='d'+str(t['id']))
    gates=''.join(g for g in CODES if evaluate(c,g,[a])['band'])
    arr.append(dict(t,category=t.get('category')or'',city=c,catpage=q['source'],date=q['accessed'][:10],page=p.name,recent=True,kind=category(t),passes=gates))
 write('checks/special0.json',arr)
 Path('checks/special0.tsv').write_text(''.join('\t'.join([str(i+1),a['city'],'d'+str(a['id']),a['name'],a['category'],str(a['r']),str(a['v']),a['passes']or'-'])+'\n'for i,a in enumerate(arr)))
 print('fresh',len(arr),Counter(t['city']for t in arr),flush=True)
def append():
 arr=read('checks/special0.json');jobs=read('checks/jobs.json')
 ids={a['id']for a in jobs}
 sel={int(x)for x in Path('checks/spec.idx').read_text().split()}
 ex=[a for i,a in enumerate(arr,1)if i in sel and a['id']not in ids]
 write('checks/jobs.json',jobs+ex);print('appended',len(ex),flush=True)
if __name__=='__main__':
 if '--list'in sys.argv:print(len(list(indices())),list(indices())[:3])
 if '--fetch'in sys.argv:pull()
 if '--extend'in sys.argv:extend()
 if '--append'in sys.argv:append()
