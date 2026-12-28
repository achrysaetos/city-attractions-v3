from public import *
from query import *
names={'bj':'beijing1','sh':'shanghai2','sz':'shenzhen26'}
def item(z,url,c):
 if not z.get('poiId') or not z.get('commentCount') or not z.get('commentScore'):return
 return dict(key='c'+str(z['poiId']),name=z['name'],native=z['name'],addr=z.get('address') or '',r=float(z['commentScore']),v=int(z['commentCount']),kind='r',url=f"https://you.ctrip.com/yougourmet/restdetail/{names[c]}/{z['poiId']}.html",listpage=url,date=today(),lat=None,lon=None,cat=[k.get('name') for k in z.get('cuisines',[]) if k.get('name')],foods=[x if isinstance(x,str) else x.get('name','') for x in z.get('foods',[])][:6],price=z.get('averagePrice',0))
def visit(c,n):
 u='https://you.ctrip.com/yougourmet/restaurantlist/'+names[c]+'/p'+str(n)+'.html'
 r,x,d=get(u)
 if r.status_code!=200 or not d:return r.status_code,[]
 y=d['initialState'].get('listPageData',{}).get('restaurants',[])
 return r.status_code,[q for z in y if (q:=item(z,u,c))]
def parse(c,nums):
 path=Path('desk/food-'+c+'.json')
 rows=json.loads(path.read_text()) if path.exists() else {}
 seen={x['key'] for k in pool(c,'screen') for x in k['obs']}
 seen.update(x['key'] for v in rows.values() for x in v)
 repeated=0
 for n in nums:
  if str(n) in rows:continue
  try:
   status,items=visit(c,n)
   if status in [403,429] or status==200 and not items:
    print(c,status,'no usable results',n);break
   ns=[x for x in items if x['key'] not in seen]
   print(c,n,status,len(items),len(ns),sum(q['v']>=120 for q in ns),flush=True)
   if ns:repeated=0
   else:repeated+=1
   if items:rows[str(n)]=items; path.write_text(json.dumps(rows,ensure_ascii=False))
   seen.update(x['key'] for x in items)
   if repeated>=4:break
  except Exception as e:print(c,n,str(e),flush=True)
  time.sleep(2)
def candidates(c):
 seen={x['key'] for k in pool(c,'screen') for x in k['obs']}
 path=Path('desk/food-'+c+'.json')
 if not path.exists():return []
 result=[]
 for p,xs in json.loads(path.read_text()).items():
  for z in xs:
   if z['key'] in seen:continue
   result.append(z);seen.add(z['key'])
 return result
if __name__=='__main__':
 if len(sys.argv)==1:
  for c in ('bj','sh','sz'):
   q=candidates(c)
   print(c,len(q))
   print([(z['key'],z['name'],z['r'],z['v']) for z in sorted(q,key=lambda x:-x['v']) if z['v']>=115])
 else:
  for c in sys.argv[1:]:parse(c,range({'bj':161,'sh':156,'sz':201}[c],201))
