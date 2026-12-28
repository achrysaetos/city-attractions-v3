"""Use the additional linked retail pages only. Keep the pre-existing first pass and measurements intact."""
from explorer import *
from opportunities import category
from top import main as urls
from qc import rows,save
from functools import lru_cache
folder=Path('raw/stores')
folder.mkdir(exist_ok=True)
codes='sg tw hk ky os ty sh bj sz'.split()
slugs='perfume_store craft_store book_store stationery_store record_store souvenir_store toy_store game_store video_game_store department_store japanese_confectionery_shop coffee_roasters pottery_classes jewelry_designer tea_house boutique tea_store art_supply_store chocolate_artisan brewery handicraft_museum tea vintage_clothing_store antique_store confectionery_store indian_sweets_shop'.split()
@lru_cache(None)
def scans(c):
 files=sorted(p for p in list(D.glob(c+'_*.json'))+list(L.glob(c+'.*.json'))+list(L.glob(c+'.json'))if p.exists())
 existing={read(p)['url'].split('?',1)[0]for p in files}
 out={}
 for p in files:
  z=read(p)
  for title,v in z.get('links',[]):
   if not '/'+urls[c]+'/' in v:continue
   u=urljoin(base,v)
   if u.split('?',1)[0] in existing:continue
   part=u.split('?',1)[0].split('/')[-1]
   if part.startswith('@')and part[1:]in slugs:out.setdefault(part[1:],u)
   if part=='hidden-gems'and '~Shopping/hidden-gems'in v and len(z.get('rows',[]))>=20:
    out.setdefault('hidden_local'if 'general'in v else 'hidden',u)
 return out
def targets(cs):
 for c in cs:
  d=scans(c)
  for k in ['hidden','hidden_local',*slugs]:
   if k in d:yield (c,k,d[k])
def fetch(cs):
 cli=Client(7.4)
 empty=0
 for c,k,u in targets(cs):
  path=folder/f'{c}_{k}.json'
  if path.exists():continue
  a=cli.get(u,path,examine)
  print(c,k,len(a.get('rows',[])),flush=True)
  if cli.blocks:break
  empty=0 if a.get('rows')else empty+1
  if empty>=7:print('Pause after empty groups',flush=True);break
def gather(cs):
 seen=set(t['id']for t in read('checks/jobs.json'))
 for c in cs:
  info=read('archive/'+c+'.json')['records']
  allids={x['placeid']for x in info if x.get('placeid')}
  old={x['key']for x in info}
  tsvs=[];data=[];n=0
  for file in sorted(folder.glob(c+'_*.json')):
   z=read(file)
   for r in z.get('rows',[]):
    n+=1
    k='d'+str(r['id']);o=dict(r,key=k)
    if r['id']in seen or k in old or r.get('placeId')in allids:continue
    seen.add(r['id'])
    g=''.join(g for g in CODES if r['r']and r['v']and evaluate(c,g,[o])['band'])
    f=dict(r,city=c,catpage=z['source'],date=z['accessed'][:10],page=file.name,recent=True,kind=category(r),passes=g)
    data.append(f);tsvs.append([k,r['name'],r['category'],r['r'],r['v'],g or '-',file.stem[len(c)+1:]])
  write('checks/'+c+'.specialists.json',data);save('checks/'+c+'.specialists.tsv',tsvs)
  print(c,n,len(data),sum(bool(x['passes'])for x in data),flush=True)
if __name__=='__main__':
 cs=[c for c in sys.argv[1:]if c in codes]or codes
 if '--fetch'in sys.argv:fetch(cs)
 if '--show'in sys.argv:
  for c in cs:print(c,len(scans(c)),' '.join(scans(c)))
 if '--list'in sys.argv:gather(cs)
