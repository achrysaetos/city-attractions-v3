"""Resolve remaining high-volume domestic listings for the Japanese cities."""
from qc import *
import glob,collections
def current(c):return (ROOT/'candidate'/f'{c}.json').is_file()
def genuine(c,loc):
 if c=='os'and re.search(r'^大阪[北南東]部',loc):return False
 if c=='ky'and re.search(r'京都南部|天橋立|丹後|綾部|湯の花|福知山|亀岡|京丹波|舞鶴',loc):return False
 return True
def records(c):
 d={}
 for r in sorted((ROOT.parent/f'atlas2/agents/japan/jalan/{c}/page').glob('*.json')):
  x=rx(r)
  for y in x.get('rows',[]):
   if not genuine(c,y['region']):continue
   y=dict(y,native=y['name'],source='Jalan',cat=y['tags'].split('、'),kind='s',listpage=x['url'],date=x['date'],location=y['region'])
   if y['key']not in d or d[y['key']]['v']<y['v']:d[y['key']]=y
 for y in rx(f'japan/{c}.indexes.json'):
  if not y['key'].startswith('j')or not genuine(c,y.get('location','')):continue
  if y['key'] not in d or d[y['key']]['v']<=y['v']:d[y['key']]=y
 return d
def log(c):
 d=records(c)
 folder='candidate'if current(c)else'pool'
 active=rx(folder+f'/{c}.json')
 suppressed=rx(folder+f'/{c}.out.json')
 keys={q['key']for x in active for q in x['obs']}|{o['key']for a,o,k in suppressed}
 missing=[y for k,y in d.items()if k not in keys]
 print(c,len(d),len(missing),'100+',sum(z['v']>=100 for z in missing))
 rank=sorted(missing,key=lambda x:(-x['v'],x['key']))
 save('checks/'+c+'.jal.tsv',[[y['key'],y['v'],y['r'],y['name'],' '.join(y['cat']),y['location'],y['url']]for y in rank])
if __name__=='__main__':
 for c in sys.argv[1:]or['ky','os','ty']:log(c)

