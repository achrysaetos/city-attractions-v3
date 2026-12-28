from review import *
from food import near
def scan(c):
 p,r=coverage(c)
 seed={k for i,ks,n in rows(c+'.challenge.tsv')for k in ks.split()}
 minr={'F':4.3,'S':4.2,'E':4.3,'R':4.2,'A':4.1}
 dd=[d for d in load(c) if len(d['obs'])>1 and d['g']!='X' and d['v']>100]
 for d in sorted(dd,key=lambda x:-x['v']):
  k=d['key'];o=sorted(d['obs'],key=lambda o:-o['v'])
  if not (d['r']>=minr[d['g']] or k in seed or k in p):continue
  if os.getenv('BELOW') and d['state']!='Below':continue
  if os.getenv('PICKS') and k not in p:continue
  if os.getenv('MULT') and len(set(a['platform']for a in o))==len(o):continue
  if not os.getenv('ALL') and (d['state']!='Below' or d['r']<minr[d['g']]):continue
  s=[d['key'],d['g'],'P'if k in p else 'R'if k in r else '-',d['state'][:1]]
  for a in o:
   s+=['%s(%s/%s) %s'%(a['key'],a['r'],a['v'],a['name'][:22])]
  print(' '.join(s))
if __name__=='__main__':scan(sys.argv[1])
