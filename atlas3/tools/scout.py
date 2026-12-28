"""Study public area pages for shop, food, entertainment and street coverage in 6 destinations.
Only public recommendation card facts are retained. Do not transfer the parent location or score.
Select dispersed parent pages, with a focus on markets, cultural and shopping areas.
"""
from ctstores import *
from qc import loc
from urllib.parse import quote
from acquire import ct_detail,select
def details(t):
 p=nextjs(t)['initialState']
 if not p.get('poiDetail'):return dict(layout=list(p)[:12])
 main=ct_detail(t)['record'];d=p['poiDetail']
 detail=d.get('noticeInfo')or{}
 note=clean(detail.get('poiNoticeTitle',''))[:151]
 main['openTime']=clean(main.get('openTime'))[:450]
 arr=[]
 for r in list(d.get('subModuleList')or[])+[dict(d.get('restaurantRecommend') or {},subType='nearbyRestaurant'),dict(d.get('sightRecommend') or {},subType='nearbySight')]:
  kind={'nearbyRestaurant':'r','nearbySight':'s','nearbyShop':'p'}.get(r.get('subType'))
  if kind:
   for q in r.get('itemList')or[]:
    try:
     label=clean(q.get('name'));key='c'+str(int(q.get('poiId')));stars=float(q.get('score'));vol=int(q.get('commentCount'))
     url=(q.get('jumpUrl')or'').split('?')[0]
     if vol>0 and 0<stars<=5 and key!='c0'and label:
      arr.append(dict(key=key,kind=kind,name=label,url=url,r=stars,v=vol,distance=q.get('distanceDesc')or''))
    except (TypeError,ValueError):continue
 used={}
 for q in arr:used.setdefault(q['key'],q)
 return dict(home=main,notice=note,card=list(used.values()))
cities='tw hk sg ty ky os'.split()
def candidates(c):
 existing=read(root/f'checks/preview/{c}.json')
 options=[(q,v)for v in existing for q in v['obs'] if q.get('key','').startswith('c') and q.get('kind')=='s' and v.get('lat') and q['url'].startswith('https://you.ctrip.com/sight/')and re.search(r'/[0-9]+[.]html',q['url'])]
 seen=set();ranks=[]
 tag=re.compile('市场|商店|商场|购物|老街|商业|步行街|商圈|老区|商店街|夜市|美食街|美食城|美丽华|士林慈|南门|中山商|商业街|心斋桥|河原町|黑门|茶屋|老舖|百货|銀座|银座|西门町|旺角|深水埗|廟街|南京町|祇园|浅草|涩谷|先斗町|银座|難波|华人|鱼市|艺术村|原宿|竹下通|古着|福街|庙街|灘|地区|唐人街|新宿|唐人坊|牛车水|小印度|乌节路|哈芝巷|甘榜|双连|书店|古董|市集|通り|街道|观光街|西阵织|批发|酒厂|酒造|电器|电子|电气|文化区|百货|奥特莱斯|海味|灣仔|湾仔')
 for q,v in options:
  u=q['url'].split('?')[0]
  if u in seen:continue
  seen.add(u);name=(q.get('native')or q['name'])
  rank=4*(name=='士林慈諴宫')+3*bool(tag.search(name))+2*(v['g']in 'AR')+1.2*(v['g']=='E')+math.log2(1+q['v'])/5
  ranks.append(dict(parent=q['key'],url=u,name=name,loc=[v['lat'],v['lon']],area=v['area'],vol=q['v'],grade=rank,g=v['g']))
 # Contradiction checks can be anchored to a distinct named market area.
 ordered=sorted(ranks,key=lambda r:(-r['grade'],r['parent']))
 people=Counter();queue=[]
 while ordered:
  def metric(r):
   closest=min([loc(r['loc'],u['loc'])for u in queue]+[2500])
   distance=min(1,closest/1300)
   return r['grade'] + (2.4 if not people[r['area']]else 0) + distance*2.25 - (2.5 if closest<360 else 0)
  best=max(ordered,key=metric)
  ordered.remove(best);people[best['area']]+=1;queue.append(best)
 return queue
def prepare():
 d={c:candidates(c)for c in cities};write('checks/scout.json',d)
 for c,l in d.items():print(c,len(l),' '.join(q['name'][:10]for q in l[:8]),len(set(q['area']for q in l[:35])))
def process(limit=2,cc=None):
 data=read('checks/scout.json')
 client=Client(7.3)
 for pos in range(limit):
  for c in cc or cities:
   if len(data[c])<=pos:continue
   t=data[c][pos]
   path=root/f'raw/cstores/{c}-{t["parent"]}.json'
   rec=client.get(t['url'],path,details)
   if client.blocks:return
   fields=rec.get('home')or{}
   print(c,pos,t['name'],fields.get('poiName','-'),len(rec.get('card',[])),dict(Counter(b['kind']for b in rec.get('card',[]))),flush=True)
def recompute(c,live=True):
 base='candidate' if live and (root/f'candidate/{c}.json').exists()else 'checks/preview'
 places=read(root/base/f'{c}.json')
 sources={q['key']for v in places for q in v['obs']}
 sources.update({q['key']for _,q,__ in read(root/base/f'{c}.out.json')})
 ranked=read('checks/scout.json')[c]
 ids=set([slugs[c],re.search('[0-9]+',slugs[c])[0]])
 docs={};disagreements=[];parents=[]
 for q in ranked:
  k=q['parent'];path=root/f'raw/cstores/{c}-{k}.json'
  if not path.exists():continue
  v=read(path)
  row=v.get('home')or{}
  if 'c'+str(row.get('poiId'))!=k:disagreements.append([q['name'],str(row.get('poiName')),k,v['source']]);continue
  parents.append((q,row,v))
  for b in v.get('card',[]):
   if b['key']in sources:continue
   if not b['url'].startswith('https://you.ctrip.com/'):continue
   dest=next((n for n in sorted(ids)if '/'+n+'/' in b['url']),None)
   if not dest:continue
   if b['key']not in docs:docs[b['key']]=dict(b,refs=[])
   docs[b['key']]['refs'].append(dict(source=v['source'],date=v['accessed'][:10],parent=k,area=q['area'],distance=b['distance'],r=b['r'],v=b['v']))
 av=sorted(docs.values(),key=lambda b:(-b['v'],b['key']))
 return av,parents,disagreements
def stats():
 for c in cities:
  av,parents,disagreements=recompute(c,live=False)
  write(root/f'checks/{c}.shopcards.json',av)
  print(c,'parents',len(parents),'mis',len(disagreements),'eligible?',dict(Counter(q['kind']for q in av if q['v']>=100)),dict(Counter(q['kind']for q in av)),'top',[(q['name'][:13],q['r'],q['v'])for q in av[:3]])
  (root/f'checks/{c}.shopcards.tsv').write_text(''.join('\t'.join(map(str,[q['key'],q['kind'],q['name'],q['r'],q['v'],q['refs'][0]['area'],q['url'],q['refs'][0]['source']]))+'\n'for q in av))
if __name__=='__main__':
 if '--plan'in sys.argv:prepare()
 elif '--fetch'in sys.argv:process(int(sys.argv[2]),sys.argv[3:])
 else:stats()
