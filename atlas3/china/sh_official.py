from decide import *
from public import *
us=[]
for z in pool('sh'):
 if (z['v']>=130 and z['g'] in 'RSAE' and z['state']=='Review') or z['key']=='w126579':
  for o in z['obs']:
   p=o.get('website')
   if not p or re.search('top-rated|wanderlog|instagram|map|facebook|tripadvisor|zhihu|weixin|baidu|dianping|alipay|travelsky|marcotogni|mafengwo|untourfood|lostplate|shhuangpu|madametuss|shinsect|shanghaimuseum.net',p):continue
   u=p.replace('http://','https://')
   if u not in us:us.append(u)
more=['www.shanghaimuseum.net/mu/frontend/pg/en/service/visit-east','www.shanghaimuseum.net/mu/frontend/pg/en/service/visit-west','www.shanghaimuseum.net/mu/frontend/pg/en/display/gallery-east','www.shanghaimuseum.net/mu/frontend/pg/en/display/gallery-west','www.shanghaipropagandaart.com/','www.shanghaierashow.com/','www.cookinshanghai.com/','www.shanghaigrandtheatre.com/','www.shanghaicircuit.com/','www.legoland.cn/shanghai/en/','www.shanghai-museum.org/','www.heatherwick.com/project/1000-trees/','www.lego.com/en-cn/stores']
us.extend(['https://'+a for a in more if a not in ['www.shanghai-museum.org/']])
def index(label,urls):
 fn=Path('desk/'+label+'.json')
 exist=json.load(fn.open()) if fn.exists() else {}
 ct=0
 for u in urls:
  if u in exist and exist[u].get('failed')!=503:continue
  r=links(u)
  print(u,r.get('title') or r.get('failed'),len(r.get('links',[])),flush=True)
  exist[u]=r;fn.write_text(json.dumps(exist,ensure_ascii=False))
  ct=ct+1 if r.get('failed')==503 else 0
  if ct>=2:break
  time.sleep(1.5)
if __name__=='__main__':index('shweb',us)
