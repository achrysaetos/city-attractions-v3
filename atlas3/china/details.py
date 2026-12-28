from c_food import *
import math
def from_gcj(lat,lon):
 x,y=lon-105.,lat-35.
 P=math.pi
 sl=math.sin
 # Correct coordinates disclosed as Gaode/GCJ-02 to approximate WGS84.
 a=-100+2*x+3*y+.2*y*y+.1*x*y+.2*math.sqrt(abs(x))
 b=300+x+2*y+.1*x*x+.1*x*y+.1*math.sqrt(abs(x))
 k=(20*sl(6*x*P)+20*sl(2*x*P))*2/3
 a+=k+(20*sl(y*P)+40*sl(y*P/3)+160*sl(y*P/12)+320*sl(y*P/30))*2/3
 b+=k+(20*sl(x*P)+40*sl(x*P/3)+150*sl(x*P/12)+300*sl(x*P/30))*2/3
 rad=lat/180*P
 mag=1-0.00669342162296594323*(sl(rad)**2);root=math.sqrt(mag)
 dlat=(a*180)/((6378245.0*(1-0.00669342162296594323))/(mag*root)*P)
 dlon=(b*180)/(6378245.0/root*math.cos(rad)*P)
 return round(lat-dlat,6),round(lon-dlon,6)
def fdetail(z,c):
 r,t,d=get(z['url'])
 if t is None or not d:return {'error':r.status_code}
 y=d['initialState']['restaurantDetail']
 if str(y['poiId'])!=z['key'][1:]: return {'error':'changed place ID'}
 obj=item(y,z.get('listpage') or z['url'],c)
 if not obj:return {'error':'No current rating'}
 obj.update(status=y.get('openTime',''),cat=[k.get('name','') for k in y.get('cuisines',[])])
 gcj=y.get('gaodeCoord',{})
 if gcj.get('lat') and gcj.get('lon'):
  a,b=from_gcj(gcj['lat'],gcj['lon'])
  obj.update(lat=a,lon=b,gcj=gcj)
 return obj
def sdetail(z,c):
 r,t,d=get(z['url'])
 if t is None or not d:return {'error':r.status_code}
 y=d['initialState']['poiDetail']
 if str(y['poiId'])!=z['key'][1:]:return {'error':'changed place ID'}
 if not y.get('commentCount') or not y.get('commentScore'):return {'error':'missing rating'}
 result={'key':z['key'],'url':z['url'],'date':today(),'native':y['poiName'],'name':y.get('poiEName',''),'r':y['commentScore'],'v':y['commentCount'],'addr':y.get('address',''),'status':y.get('openInfo',{}).get('openTime','')[:450],'notice':y.get('noticeInfo',{}).get('poiNoticeTitle','')[:110]}
 intro=norm(re.sub('<.+?>',' ',y.get('introduction','')))
 terms=re.findall(r'[\u4e00-\u9fa5A-Z0-9]{2,11}(?:店|街|剧院|剧团|故居|路|展览馆|中心|剧场|公园|码头|村|土楼|书院|城墙|庙|门|岛|楼|馆|桥|港|小镇|塔|文化园|花园|山|湖|演出|潜水|滑雪|展厅|长廊|殿|牌坊|广场|街区|海滩|旧址|海岸|展品|展区|展馆|灯塔|剧目|场地|街巷|铁轨|古井|表演|长城|遗址|文物|水池|亭|峰|寺|林|谷|口岸|运河|教堂|画廊|栈道|创意园|轮船|工厂|海湾|步道|峡谷|博物馆|步行街)',intro)
 result['terms']=list(dict.fromkeys(terms))[:22]
 # Save only structured recommendations and identifiers. No raw user comments are stored.
 result['links']=[]
 for g in y.get('subModuleList',[]):
  for a in g.get('itemList',[]):
   if not a.get('poiId') or not a.get('commentCount') or not a.get('score'):continue
   result['links'].append({k:a.get(k) for k in ('poiId','name','score','commentCount','jumpUrl','distanceDesc')}|{'group':g['subType']})
 return result
def run(c,keys,typ='s',dirname='detail',delay=2):
 cache=Path('desk/'+dirname+'-'+c+'.json')
 data=json.loads(cache.read_text()) if cache.is_file() else {}
 lookup={q['key']:q for a in pool(c) for q in a['obs'] if q['platform']=='c'}
 lookup.update({q['key']:q for q in candidates(c)})
 for k in keys:
  if k in data:continue
  z=lookup.get(k)
  if not z or z['kind'] not in ('r','s'):continue
  try:
   obj=(fdetail if z['kind']=='r' else sdetail)(z,c)
   print(c,k,obj.get('native'),obj.get('r'),obj.get('v'),obj.get('error'),flush=True)
   if obj.get('error') in [403,429,503]:break
   data[k]=obj; cache.write_text(json.dumps(data,ensure_ascii=False))
  except Exception as e:print('failed',k,repr(e),flush=True)
  time.sleep(delay)
if __name__=='__main__':
 if sys.argv[1]=='food':
  for c in ('sh','bj'):run(c,[z['key'] for z in candidates(c) if z['v']>=115],dirname='fdetail')
 else:run(sys.argv[1],sys.argv[2:])
