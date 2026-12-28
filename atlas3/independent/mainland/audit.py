from pathlib import Path
from collections import Counter,defaultdict
import re,json,math,unicodedata,sys,functools
home=Path(__file__).resolve().parent
root=home.parent.parent
sys.path.insert(0,str(root/'common'))
import rule
def tsv(p): return [line.split('\t') for line in p.read_text().splitlines() if line]
def output(p,rows):
 rows=[[str(y) for y in x] for x in rows]; assert all(all('\n' not in y and '\t' not in y for y in x) for x in rows)
 p.write_text(''.join('\t'.join(x)+'\n' for x in rows))
def get(c):
 b=root/'blind'/c
 data=json.loads((b/'review'/f'{c}.json').read_text())
 out=json.loads((b/'review'/f'{c}.out.json').read_text())
 dis=tsv(b/'team'/f'{c}.discovery.tsv')
 seeds=tsv(home/f'{c}.blind.tsv')
 return data, out, dis, seeds
def number(c): return {v['key']:v for v in get(c)[0]}
def desc(r): return str(r['key'])+' '+(r['native'] or r['name'])+' '+r['g']+str(r['r'])+'/'+str(r['v'])+('+' if r['allowed'] else ('!' if r['state']!='Below' else ''))
def query(c,*args):
 data,out,dis,s=get(c)
 print(*args)
 for r in sorted(data,key=lambda x:-x['v']):
  if any(re.search(a,' '.join(r['alt'])+' '+r['addr'],re.I) for a in args):
   print(desc(r),r['addr'][:35],r['area'],r['lat'],r['lon'],[(v['platform'],v['r'],v['v']) for v in r['obs']][1:]or '')
def detail(c,*names):
 data,out,dis,s=get(c)
 for r in data:
  if r['key'] in names:
   print(r['key'],r['name'],r['native'],r['addr'],r['lat'],r['lon'],r['pinnote'],r['allowed'])
   for v in r['obs']:
    print(' ',v['key'],v['name'],v.get('native',''),v.get('addr',''),v.get('status',''),v.get('closed'),v.get('lat'),v.get('lon'),v.get('r'),v.get('v'),v.get('cat'),v.get('foods',''),v.get('desc',''))
   for e in dis:
    if r['key'] in e[-1].split(): print(e[4],e[2])
 for k,o,t in out:
  if k in names:print('O',k,t,o)
if __name__=='__main__':
 if len(sys.argv)>1:(detail if sys.argv[1]=='detail' else query)(sys.argv[2],*sys.argv[3:])
 else:
  for c in 'sh sz bj'.split():
   data,out,dis,s=get(c)
   print(c,len(data),Counter(v['state'] for v in data),Counter(v['g'] for v in data if v['state']=='Review'),Counter(x[2] for x in out),Counter(v['platform'] for r in data for v in r['obs']))
   print('unlocated high',len([v for v in data if v['state']!='Review' and v['v']>=100 and v['r']>=4.2 and v['lat']==None]))
   print('mismatch allowed',Counter(v['g'] for v in data if v['allowed'] and v['g'] not in v['allowed']))
   print('high',[(v['key'],v['name'],v['v']) for v in sorted(data,key=lambda x:-x['v'])[:12]])
