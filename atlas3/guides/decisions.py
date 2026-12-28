from table import *
keyby={}; keyu={};same={};ab={}; why={};basis={}
def parse(pattern,source=None,override=False):
 t=''
 for r in pattern.splitlines():
  if not r.strip()or r.strip().startswith('#'):continue
  if r.startswith('['):t=r[1];continue
  left,sel,*notes=r.split(None,2)
  for c in left.split('/'):
   ks=seq(c,t);lead=ks[0]
   for u in ks:
    assert u in units,(r,u)
    if u in keyu and not override:raise AssertionError((u,ab[u],keyu[u],r))
    if sel.startswith('@'):
     ref=unum(sel[1:],t)
     assert ref in keyu,r
     same[u]=same[ref];keyu[u]=keyu[ref];ab[u]=ab[ref];why[u]=notes[0]if notes else why[ref];basis[u]=r;continue
    code=sel[0]if sel[0]in '~?!$x' else '-'
    val=sel[1:] if code!='-' else sel
    if not code or code=='-':code='-'if val=='-'else'='
    if val in ('-',''):val=''
    if val.isdigit():val=proposals[u][int(val)-1][-1]
    assert not val or val in pool,(r,val)
    assert val or code!='=',r
    keyu[u]=val;ab[u]=code;why[u]=notes[0]if notes else'';same[u]=lead if ','in c else u
    basis[u]=r
for f in sorted((home/'resolve').glob('*.txt')):
 parse(f.read_text(),f,override=f.name.startswith('z'))
def check():
 q=Counter(ab.values());print(len(keyu),'of',len(units),dict(q),'Pending',dict(Counter(k[0]for k in units if k not in keyu)))
 for u in keyu:
  if same[u]!=u and (ab[u]!=ab[same[u]]or keyu[u]!=keyu[same[u]]):print('Split?',u,same[u],keyu[u],keyu[same[u]])
def confirm(s='',t=''):
 ks=seq(s,t) if s else list(keyu)
 for u in ks:
  if u not in ab:print('open',u,mstr(u));continue
  print(u,mstr(u)[:30],ab[u],keyu[u],names.get(keyu[u],''),(' '+why[u])if why.get(u)else'')
def todo(t='',n=40,cut=0,refs=False,start=1,stop=10000,**k):
 arr=[u for u in units if u not in keyu and u[0]in(t or 'ASFRE')and start<=int(u[1:])<=stop and len(af(u))>=cut][:n]
 explain(arr,refs=refs,**k)
if __name__=='__main__':check()
