from details import *
from collections import Counter
def numbers(c,src):
 r,x,d=get(src['url'])
 if x is None or not d:return {'error':r.status_code}
 raw=d['initialState']; rest=raw['restaurantDetail'];k=src['key']
 if str(rest['poiId'])!=k[1:]:return {'error':'wrong branch'}
 comments=raw.get('commentList',[])
 date=today()
 stats={a:raw.get('commentData',{}).get(a) for a in ('totalCollapseCount','totalCount','totalHideCount')}
 stats.update(visibleTotal=raw.get('commentListTotal'),displayed=len(comments),scales=dict(Counter(p.get('score') for p in comments)),years=dict(Counter(str(p.get('publishTime'))[:4] for p in comments)),onlineLabels=dict(Counter(p.get('fromTypeText') for p in comments)))
 recs=[q for z in raw.get('moreRestaurantList',[]) if (q:=item(z,src['url'],c))]
 public=[]
 for s in x.xpath('//body//text()[not(ancestor::script or ancestor::style)]'):
  s=s.strip()
  if len(s)<25 and re.search(r'\d.+(?:点评|评论|评价|条|分)|评分|(?:点评|评价|评论).+\d',s):public.append(s[:25])
 card=item(rest,src.get('listpage') or src['url'],c)
 if not card:return {'error':'No public data'}
 card.update(id=k,stats=stats,public=public[:8],nearby=recs,status=rest.get('openTime',''),category=[n.get('name','') for n in rest.get('cuisines',[])],notice=str(rest.get('notice',''))[:75],foods=[a if isinstance(a,str) else a.get('name','') for a in rest.get('foods',[])][:15])
 gcj=rest.get('gaodeCoord',{})
 if gcj.get('lat') and gcj.get('lon'):
  card.update(lat=from_gcj(gcj['lat'],gcj['lon'])[0],lon=from_gcj(gcj['lat'],gcj['lon'])[1])
 return card
def checks(c,ks):
 fn=Path('desk/fstats-'+c+'.json')
 saved=json.loads(fn.read_text()) if fn.exists() else {}
 lookup={x['key']:x for y in pool(c) for x in y['obs'] if x['kind']=='r' and x['platform']=='c'}
 for k in ks:
  if k in saved or k not in lookup:continue
  try:
   result=numbers(c,lookup[k])
   if result.get('error'):print(c,k,result);break
   saved[k]=result
   print(c,k,result['v'],result['stats'].get('totalCount'),result['status'],flush=True)
   fn.write_text(json.dumps(saved,ensure_ascii=False))
  except Exception as e:print(c,k,e);continue
  time.sleep(2.1)

if __name__=='__main__':
 from decide import names as remaining
 keys=[]
 for x in remaining('sh','F'):
  keys.extend(y['key'] for y in x['obs'] if y.get('kind')=='r' and y['platform']=='c' and (x['v']>=300 or x['r']>=4.8 or any(c in x['native'] for c in ['面','蟹','点心','老','上海','茶','虾','素','酒','咖啡','上海','菜馆','味馆','淮海','白斩鸡','汤包','店','烧饼'])))
 checks('sh',sys.argv[1:] or keys)
