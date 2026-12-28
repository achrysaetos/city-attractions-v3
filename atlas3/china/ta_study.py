from ta_records import *
from query import *
def rows(c,minn=1):
 seen=set()
 existing={z['key']:x for x in pool(c) for z in x['obs']}
 for src,x in json.load(open('desk/ta-'+c+'.json')).items():
  for k,y in x.get('items',{}).items():
   if k in seen or y.get('v',0)<minn:continue
   seen.add(k)
   yield {**y,'existing':existing.get(k,{}).get('key','-')}
if __name__=='__main__':
 for c in ['sz','sh','bj']:
  for x in sorted(rows(c,int(sys.argv[1]) if len(sys.argv)>1 else 1),key=lambda x:-x['v']):
   if x['existing']=='-':print(c,x['key'],x['r'],x['v'],x['name'][:76])
