"""Apply hand-reviewed amendments to visitor notes and decisions. No scoring overrides."""
from v2 import *
import sys
def write(f,t):
 f.write_text('\n'.join(t)+'\n')
def dictionary(c,f,supp=False):
 file=Path(('release/' if supp else 'edits/')+c+'.'+f)
 row=file.read_text().splitlines() if file.exists() else []
 return file,dict([j.split('|',1) for j in row if j and not j.startswith('#')])
def apply(s):
 groups=defaultdict(list)
 for t in s.splitlines():
  if t.lstrip().startswith('#')or not t.strip():continue
  a,b=t.split('|',1)
  c,k,o=a.split()
  assert len(b)>0 and c in CITIES
  assert not re.search('[;]',b) if o!='site'else True
  groups[c].append((k,o,b))
 for c,ls in groups.items():
  why=visitor(c);drop=dropped(c)
  ids=set(why);total=ids|set(drop);rev=0
  guide=get_guide(c)
  settings={f:dictionary(c,f,f=='urls')for f in ('urls','address','pin')}
  change=set()
  for k,op,b in ls:
   if op=='remove':
    assert k in total
    why.pop(k,None)
    drop[k]=b
   elif op in TESTS:
    assert k in total and '|'not in b
    drop.pop(k,None)
    why[k]=(op,b)
   elif op=='guide':
    vals=b.split('|')
    assert vals[0]in CATEGORIES and len(vals)in [3,4] and all(vals)
    guide[k]=tuple((vals+[None])[:4])
   elif op in ('tip','name','native','cat'):
    assert '|' not in b
    v=list(guide[k]);v[dict(tip=2,name=1,native=3,cat=0)[op]]=b
    guide[k]=tuple(v)
   elif op in ('site','addr','pin'):
    code={'site':'urls','addr':'address','pin':'pin'}[op]
    if code=='urls':assert b.startswith('https://')
    settings[code][1][k]=b
    change.add(code)
   else:raise ValueError(op)
  assert all(k in guide for k in why)
  assert not set(why)&set(drop)
  assert len(why)<=500
  g=defaultdict(list)
  for k,reason in drop.items():g[reason].append(k)
  write(Path('edits/'+c+'.drop'),[' '.join(row)+'|'+reason for reason,row in g.items()])
  write(Path('edits/'+c+'.why'),['|'.join([k,*v])for k,v in why.items()])
  write(Path('edits/'+c+'.guide'),['|'.join([k,*[a for a in v if a]])for k,v in guide.items()])
  for m in change:
   path,updates=settings[m];write(path,[k+'|'+v for k,v in updates.items()])
  print(c,len(ls),len(why),'new',set(why)-ids,'lost',ids-set(why))
if __name__=='__main__':apply(sys.stdin.read())
