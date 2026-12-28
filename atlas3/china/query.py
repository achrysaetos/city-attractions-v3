import sys,re,json,os,functools,collections
from pathlib import Path
@functools.lru_cache(None)
def pool(c,source='pool'):
 p=Path('../'+source+'/'+c+'.json')
 if not p.exists():p=Path('../screen/'+c+'.json')
 return json.loads(p.read_text())
def record(c,key,source='pool'):return next((k for k in pool(c,source) if k['key']==key),None)
def lookup(c,terms,details=0,source='pool',state='',cat='',floor=0):
 filt=re.compile(terms,re.I);matches=[]
 for r in pool(c,source):
  name=r['name']+(' '+r['native'] if r['native'] and r['name']!=r['native'] else '')
  if state and r['state'] not in state.split(','):continue
  if cat and r['g'] not in cat:continue
  if r['v']<floor:continue
  if not filt.search('|'.join([r['key'],r['name'],r['native'],*r['alt']])):continue
  text=f"{r['key']} {r['g']}{r['state'][0]} {r['r']}·{r['v']} {name}"
  if details>=1:text+=' / '+r['area']+' '+r['addr']
  if details>=2:text+=' '+str(r['tags'])+' '+' '.join([x['key']+' '+str(x.get('foods','')) for x in r['obs']])
  if details>=3:text+=' '+r['url']+' '+str((r['lat'],r['lon']))
  matches.append((r['v'],text))
 return [t for n,t in sorted(matches,reverse=True)]
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser()
 p.add_argument('city')
 p.add_argument('terms',nargs='?',default='.')
 p.add_argument('-d',default=0,action='count')
 p.add_argument('-s',default='pool')
 p.add_argument('-v',type=int,default=0)
 p.add_argument('-c',default='')
 p.add_argument('-t',default='')
 args=p.parse_args()
 for x in lookup(args.city,args.terms,args.d,args.s,args.t,args.c,args.v):print(x)
