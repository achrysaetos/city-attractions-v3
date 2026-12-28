from check import *
from collections import Counter
def summaries(c):
 choices0=json.loads(Path(c+'.freeze.json').read_text())
 lookup={str(i):v for i,v in enumerate(choices0,1)}
 refs={x[0]:x[1] for x in tsv(c+'.refs')}
 def url(s):
  if s in lookup:return lookup[s][8]
  if s in refs:return refs[s]
  if s=='-' or s.startswith('http'):return s
  raise Exception(s)
 seen={};flags=[];disc=[]
 for raw in Path(c+'.work').read_text().splitlines():
  if not raw.strip() or raw.startswith('#'):continue
  n,text=raw.split(' ',1)
  assert n in lookup and n not in seen,n
  name=lookup[n][3];k=lookup[n][0]
  typ={'?':'Revise','!':'Remove'}.get(text[0],'Keep')
  text=text.lstrip('?!').strip()
  assert text and '\t' not in text
  seen[n]=(k,name,typ,text)
 for x in tsv(c+'.action'):
  n,what,why,src=x
  assert n
  flags.append((lookup[n][0] if n in lookup else n,what,why,url(src)))
 if Path(c+'.web').exists():
  for s in Path(c+'.web').read_text().splitlines():
   if not s.strip()or s.startswith('#'):continue
   if '\t' in s:g,n,u,t,k=s.split('\t');u=url(u)
   else:
    num,t=s.split(' ',1)
    id,*opt=num.split('/')
    k,g,_,n,*_=lookup[id]
    u=url(opt[0] if opt else id)
   assert u!='-'
   d=json.loads(fn(u).read_text());assert d.get('code')==200,(u,d)
   disc.append((g,n,u,d['at'][:10],t,k))
 write(c+'.checked.tsv',[seen[n]for n in lookup if n in seen]);write(c+'.flags.tsv',flags);write(c+'.discovery.tsv',disc)
 print('Checked',len(seen),Counter(i[2]for i in seen.values()),'flags',len(flags),'discovery',len(disc),'remaining',list(x for x in lookup if x not in seen)[:10])
 print('Needs flags',[k for k,n,t,why in seen.values()if t!='Keep' and not any(f[0]==k for f in flags)])
if __name__=='__main__':summaries(sys.argv[1])
