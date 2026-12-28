"""District-based public index pages missed on city-level results."""
from extension import *
from pending import pending
AREAS_EXTRA={'sz':['Futian District','Luohu District','Nanshan District','Bao\'an District','Longgang District','Yantian District','Longhua District','Dapeng New District','Guangming District','Pingshan District'],
 'sh':['Huangpu District','Pudong',"Jing\'an District",'Xuhui District','Changning District','Hongkou District','Yangpu District','Minhang District','Putuo District','Songjiang District','Qingpu District','Baoshan District','Jiading District','Jinshan District','Fengxian District','Chongming District'],
 'bj':['Dongcheng District','Chaoyang District','Xicheng District','Haidian District','Fengtai District','Shijingshan District','Changping District','Shunyi District','Tongzhou District','Yanqing District','Daxing District','Huairou District','Miyun District','Fangshan District','Pinggu District','Mentougou District']}
def new_sections(f,c,t):
 for name in AREAS_EXTRA[c]:
  if t and name not in t:continue
  url=HR+'China/cities/'+quote_plus(name)+'/all'
  for p in range(1,6):
   req=url if p==1 else url+'/'+str(p)
   o=f.page(keydir(c,name,'r',p),req,parse_directory)
   if not o or not o['rows']:break
   ll=o['rows']
   print(utc(),c,name,p,len(ll),ll[0]['name'][:20],ll[0]['v'],ll[-1]['v'],sum(1 for x in ll if qualifies(x,c)),flush=True)
   if len(ll)<50 or not o.get('next') or ll[-1]['v']<(50 if c=='sz' else 76):break
if __name__=='__main__':
 f=Fetch(10.1)
 t=load('raw/top/regions-cn.json')['links']
 jobs=sys.argv[1:]
 if not jobs:jobs=['+sz','+sh','+bj']
 for arg in jobs:
  c=arg.lstrip('?!+-')
  if arg[0]!='-':new_sections(f,c,t if arg[0]!='!' else {})
  cut=plan(c)
  pending(c)
  if arg[0]not in '+!':fetch_batch(f,c,cut)
 print(utc(),'done',flush=True)
