from sh_validate import *
def collect(c,k):
 z=record(c,k)
 url=z['url'] if z else "https://you.ctrip.com/sight/shanghai2/3746.html?poiType=3"
 r,t,d=get(url)
 if t is None or not d:return {'error':r.status_code}
 y=d['initialState']['poiDetail']
 if str(y['poiId'])!=k[1:]:return {'error':'different venue'}
 intro=norm(re.sub('<.+?>',' ',y.get('introduction','')))
 locs=['汤池','更衣','浴衣','干蒸','汗蒸','桑拿','沐浴','按摩','泡汤','洗浴','水疗','水果','饮品','剧场','围炉','茶艺','休息','餐食','餐饮','点心','自助','电玩','露台','甜点','茶饮','户外','浴池','温泉','水疗','影院','剧本','榻榻米','园林','庭院','和服','露天','温泉池','休闲','桑拿房','泡浴','汤泉','汉服','服装','菜肴','宫廷','唐','宋','蜀','川剧','舞蹈','编钟','古乐','服饰','妆造','戏剧','面具','灯光','国风','古风','历史','巴蜀','舞台','演艺','餐厅','登船','证件','护照','身份','乐高','积木','上海','小火车','迷你','城市','模型','江南','号','公里','酒店','住宿','公园','小镇','雪场','滑道','观光','歌舞','场景','山水','大型','展厅','剪纸','版画','刺绣','木雕','龙舟','民俗','乐器','民居','非遗','民族','老街','塔楼','摄影','360°','90°','虹口','云端','天台','外滩','摩天','北外滩','地标','太空','测量','航天','长征','火箭','船舶','工程','点灯','音乐','乐队','票','套票','露营','机车','主题','自助','跨年','门店','身份证','演出']
 result=dict(key=k,url=url,date=today(),native=y.get('poiName'),name=y.get('poiEName'),v=y.get('commentCount'),r=y.get('commentScore'),addr=y.get('address'),terms={a:intro.count(a) for a in locs if a in intro},length=len(intro))
 facts=re.findall(r'[^，。：！？、 ]{2,19}(?:汤池|浴衣|汗蒸|温泉|洗浴|入场|入园|桑拿|提供|提醒|汉服|妆造|票|费用|演出|舞蹈|套票|民俗|非遗|服饰|迷你|乐高|积木|摄影|预订|支付|收费|提前|游乐园|浴场|通票|身份|证件|门票|需预约|玻璃|景观|画廊|集市|室内|刺绣|艺术|开放|演艺|测量|航天)[^，。：！？、 ]{0,11}',intro)
 result['summary']=list(dict.fromkeys(facts))[:13]
 return result
if __name__=='__main__':
 fn=Path('desk/shscope.json')
 saved=json.loads(fn.read_text()) if fn.exists() else {}
 errors=0
 for k in ('c148930981','c83716862','c152870269','c145736045','c76149','c149628236','c10533492','c149996798','c143174242','c103374534','c98472','c140950753','c13412802','c10534110','c150005760'):
  if not '2026-12-27 02:07:00' <= str(datetime.now(timezone.utc)) < '2026-12-27 02:20:30':break
  if k in saved:continue
  try:
   v=collect('sh',k);print(k,v.get('native'),v.get('r'),v.get('v'),v.get('error'),flush=True)
   if v.get('error') in (403,429):break
   errors=errors+1 if v.get('error') else 0
   if not v.get('error'):saved[k]=v;fn.write_text(json.dumps(saved,ensure_ascii=False))
  except Exception as e:print(repr(e),flush=True);errors+=1
  if errors>=3:break
  time.sleep(2.25)
