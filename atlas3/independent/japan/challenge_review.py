import sys,os,math,collections,re,pathlib
sys.dont_write_bytecode=True
sys.path.insert(0,'../../tools')
from qc import Q,loc,ROOT,rows
z=sys.argv[1]
assert z!='ty' or (ROOT/'blind/ty/team/ty.picks.tsv').is_file()
a=Q(z)
d=a.d;p=a.notes
if z=='ty':
 import json
 p={n[0]:n for n in json.load(open('ty.selections.json'))}
def obs(x):return ' '.join(o['key']+':'+str(o['r'])+'/'+str(o['v']) for o in x['obs'])
def proof(x):return ','.join(o['key'][0]+str(o['r'])+'/'+str(o['v']) for o in x['obs'])
def brief(x):return ' '.join([x['key'],x['name'][:34],proof(x),x['band'],x['state']])
def v(k):
 x=d[k];return ('+' if k in p else '-')+' '+brief(x)
def rate(x):
 return str(x['r'])+'·'+str(x['v'])+' '+str(round(x['q'],2))
def misses(cat='ASFER',no=False):
 for i,(r,seed) in enumerate(zip(pathlib.Path(z+'.challenge.tsv').read_text().splitlines(),pathlib.Path(z+'.seeds.tsv').read_text().splitlines()),1):
  i,keys,n=r.split('\t');c,en,ja=seed.split('\t')
  if c not in cat: continue
  aa=[d[k] for k in keys.split() if k in d]
  if any(x['key'] in p for x in aa):continue
  if no and not any(x['band'] for x in aa):continue
  print(i,c,en,' | '.join(brief(x) for x in aa))
def left(cat='ASFER'):
 for x in sorted(a.arr,key=lambda v: (v['g'],-v['v'])):
  if x['g'] in cat and x['key'] not in p and x['band']: print(x['g'],brief(x))
def notes(cat='ASFER',full=False,st=0,end=9999):
 for i,(k,(kk,c,g,n,nat,t,w,h,url)) in enumerate(p.items()):
  if c not in cat or not st<=i<=end: continue
  x=d.get(k)
  print(i,k,c+g,n,nat,proof(x) if x else '?')
  print(w,h)
  if full: print(x['addr'][:105],url)
def index(cat='ASFER'):
 print('|'.join(f'{i} {n[3]}' for i,(k,n) in enumerate(p.items()) if n[1] in cat))
def k(i):return list(p)[i]
def briefq(keys,why=False):
 a.pr(' '.join(k(int(v)) if v.isdigit() else v for v in keys.split()),True,why)
if __name__=='__main__':
 if len(sys.argv)==2:
  print('Accepted',collections.Counter(n[1] for n in p.values()),'Unmatched',[k for k in p if k not in d])
  print('Other eligible',collections.Counter(x['g'] for x in a.arr if x['key'] not in p and x['band']))
  misses(no=True)
 else: exec(sys.argv[2])
